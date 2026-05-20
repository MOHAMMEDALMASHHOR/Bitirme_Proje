import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/..')
try:
    from ai_engine import generate_threat_narrative
except ImportError:
    def generate_threat_narrative(*args): return "AI Engine not found."

st.set_page_config(page_title="Advanced Timeline Intelligence", page_icon=":material/history:", layout="wide")

# Matte Dark CSS
custom_css = """
<style>
body { background-color: #000000; color: #e5e5e5; }
.feed-container {
    background: #121212;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 1rem;
    height: 300px;
    overflow-y: auto;
}
.feed-item {
    padding: 10px;
    border-left: 4px solid #58a6ff;
    margin-bottom: 8px;
    background: #1a1a1a;
    border-radius: 4px;
}
.crit-high { border-left-color: #f85149; }
.crit-med { border-left-color: #d29922; }
.crit-low { border-left-color: #58a6ff; }
.crit-none { border-left-color: #3fb950; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title(":material/history: Advanced Timeline & Threat Intelligence")
st.markdown("Chronological attack progression, MITRE ATT&CK mappings, and Kill Chain analysis.")

# MITRE ATT&CK Map
MITRE_MAP = {
    "PortScan": "Active Scanning (T1595)",
    "BruteForce": "Brute Force (T1110) / Credential Stuffing",
    "DDoS": "Network Denial of Service (T1498)",
    "BENIGN": "Normal Activity"
}

# Severity Map
SEVERITY_MAP = {
    "PortScan": "Low",
    "BruteForce": "High",
    "DDoS": "Critical",
    "BENIGN": "None"
}

@st.cache_data
def load_timeline_data():
    try:
        with open("../ag_trafik_projesi/outputs/attack_timeline.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        
        rows = []
        for attacker in data:
            src_ip = attacker["Attacker_Identity"]
            for event in attacker["Attack_Events"]:
                attack_type = event["PredictedLabel"]
                rows.append({
                    "Attacker Identity": src_ip,
                    "Timestamp": pd.to_datetime(event["Timestamp"]),
                    "Dst Identity": event["Dst Identity"],
                    "Attack Type": attack_type,
                    "Kill Chain Phase": event["KillChainPhase"],
                    "MITRE ATT&CK": MITRE_MAP.get(attack_type, "Unknown"),
                    "Severity": SEVERITY_MAP.get(attack_type, "Unknown")
                })
        
        return pd.DataFrame(rows)
    except Exception as e:
        return pd.DataFrame()

df = load_timeline_data()

if df.empty:
    st.error("Timeline data not found. Please run the ML pipeline first.")
else:
    # Sidebar Filters
    st.sidebar.header("Filter Timeline")
    selected_ips = st.sidebar.multiselect("Attacker Identities", options=df["Attacker Identity"].unique(), default=df["Attacker Identity"].unique())
    selected_phases = st.sidebar.multiselect("Kill Chain Phases", options=df["Kill Chain Phase"].unique(), default=df["Kill Chain Phase"].unique())
    selected_severity = st.sidebar.multiselect("Severity", options=df["Severity"].unique(), default=df["Severity"].unique())
    
    filtered_df = df[
        (df["Attacker Identity"].isin(selected_ips)) & 
        (df["Kill Chain Phase"].isin(selected_phases)) &
        (df["Severity"].isin(selected_severity))
    ]
    
    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
    else:
        attack_colors = {
            "BENIGN": "#3fb950",
            "PortScan": "#58a6ff",
            "BruteForce": "#d29922",
            "DDoS": "#f85149"
        }

        st.markdown("### :material/smart_toy: AI Analyst Narration")
        # Generate summary for the filtered data
        if not filtered_df.empty:
            sample_attacker = filtered_df['Attacker Identity'].iloc[0]
            # Convert filtered df to event list for AI
            events = filtered_df[filtered_df['Attacker Identity'] == sample_attacker].to_dict('records')
            narration = generate_threat_narrative(sample_attacker, events)
            st.info(f"**Narration for {sample_attacker}:** {narration}")

        st.divider()

        tab1, tab2, tab3 = st.tabs([":material/timeline: Chronological Timeline", ":material/local_fire_department: Attack Heatmap", ":material/account_tree: Attack Path (Sankey)"])

        with tab1:
            # Main Interactive Timeline Chart
            fig = px.scatter(
                filtered_df,
                x="Timestamp",
                y="Attacker Identity",
                color="Attack Type",
                color_discrete_map=attack_colors,
                hover_data=["Dst Identity", "Kill Chain Phase", "MITRE ATT&CK", "Severity"],
                title="Horizontal Attack Flow Visualization",
                labels={"Attacker Identity": "Threat Actor ID"},
                height=500
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#c9d1d9'),
                xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
                legend=dict(bgcolor='rgba(0,0,0,0)')
            )
            fig.update_traces(marker=dict(size=12, opacity=0.8, line=dict(width=1, color='white')))
            st.plotly_chart(fig, use_container_width=True)

        with tab2:
            # Density Heatmap
            fig_heat = px.density_heatmap(
                filtered_df, 
                x="Timestamp", 
                y="Attack Type",
                title="Attack Density over Time",
                color_continuous_scale="Reds",
                height=400
            )
            fig_heat.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#c9d1d9'))
            st.plotly_chart(fig_heat, use_container_width=True)

        with tab3:
            # Sankey Diagram (Attack Path: Attacker -> Dst -> Attack Type)
            # Create nodes and links
            nodes = list(filtered_df['Attacker Identity'].unique()) + list(filtered_df['Dst Identity'].unique()) + list(filtered_df['Attack Type'].unique())
            node_indices = {node: i for i, node in enumerate(nodes)}
            
            source = []
            target = []
            value = []
            
            # Attacker -> Dst
            for (src, dst), group in filtered_df.groupby(['Attacker Identity', 'Dst Identity']):
                source.append(node_indices[src])
                target.append(node_indices[dst])
                value.append(len(group))
                
            # Dst -> Attack Type
            for (dst, atk), group in filtered_df.groupby(['Dst Identity', 'Attack Type']):
                source.append(node_indices[dst])
                target.append(node_indices[atk])
                value.append(len(group))
                
            fig_sankey = go.Figure(data=[go.Sankey(
                node = dict(
                  pad = 15,
                  thickness = 20,
                  line = dict(color = "black", width = 0.5),
                  label = nodes,
                  color = "#58a6ff"
                ),
                link = dict(
                  source = source,
                  target = target,
                  value = value
              ))])
            fig_sankey.update_layout(title_text="Threat Actor Path Visualization", font_size=10, paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#c9d1d9'))
            st.plotly_chart(fig_sankey, use_container_width=True)

        st.divider()

        # Real-time Threat Activity Feed & Event Logs
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader(":material/satellite_alt: Live Threat Activity Feed")
            feed_html = '<div class="feed-container">'
            
            # Sort by time, take top 50 for feed
            feed_events = filtered_df.sort_values("Timestamp", ascending=False).head(50)
            for _, row in feed_events.iterrows():
                time_str = row['Timestamp'].strftime('%H:%M:%S')
                sev = row['Severity']
                sev_class = "crit-none"
                if sev == "Critical": sev_class = "crit-high"
                elif sev == "High": sev_class = "crit-med"
                elif sev == "Low": sev_class = "crit-low"
                
                feed_html += f"""
                <div class="feed-item {sev_class}">
                    <b>[{time_str}]</b> {row['Attacker Identity']} triggered <b>{row['Attack Type']}</b><br/>
                    <small><i>Phase: {row['Kill Chain Phase']} | {row['MITRE ATT&CK']}</i></small>
                </div>
                """
            feed_html += '</div>'
            st.markdown(feed_html, unsafe_allow_html=True)
            
        with col2:
            st.subheader("Detailed Incident Logs")
            st.dataframe(
                filtered_df.sort_values("Timestamp", ascending=False),
                use_container_width=True,
                column_config={
                    "Timestamp": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm:ss")
                }
            )
