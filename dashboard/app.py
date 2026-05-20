import streamlit as st
import json
import pandas as pd
import os
import time

try:
    from ai_engine import generate_threat_narrative, generate_mitigation_suggestions, generate_report_markdown
except ImportError:
    # Handle if run from different dir
    def generate_threat_narrative(*args): return "AI Engine not found."
    def generate_mitigation_suggestions(*args): return ["Monitor traffic"]
    def generate_report_markdown(*args): return "# Report Generation Failed"

st.set_page_config(
    page_title="AI Cyber Threat Intelligence",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Matte Dark Minimalist CSS
custom_css = """
<style>
/* Dark Theme Base */
body {
    background-color: #000000;
    color: #e5e5e5;
}
/* Matte Cards */
div.css-1r6slb0, div.css-12oz5g7 {
    background: #121212;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: none;
}
/* Headers */
h1, h2, h3 {
    color: #ffffff !important;
    font-weight: 500;
}
.metric-container {
    background: #1a1a1a;
    border-left: 3px solid #3fb950;
    border-radius: 6px;
    padding: 1.2rem;
}
.metric-critical {
    border-left: 3px solid #f85149;
}
.metric-warn {
    border-left: 3px solid #d29922;
}
/* AI Panel & New Cards */
.ai-panel, .recent-alerts {
    background: #121212;
    border: 1px solid #1f1f1f;
    border-radius: 8px;
    padding: 1.5rem;
    margin-top: 1rem;
}
/* IDS Terminal */
.ids-terminal {
    background-color: #050505;
    border-radius: 6px;
    padding: 15px;
    font-family: 'Courier New', Courier, monospace;
    font-size: 14px;
    color: #3fb950;
    height: 250px;
    overflow-y: auto;
    border: 1px solid #1f1f1f;
}
.terminal-header {
    color: #8b949e;
    margin-bottom: 10px;
    font-size: 16px;
    font-family: sans-serif;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title(":material/security: AI-Enhanced Cyber Threat Intelligence")
st.markdown("SOC Investigator Console: Real-time attack reconstruction and AI narrative generation.")

# Load Real Data
metrics_path = "../ag_trafik_projesi/outputs/model_metrics.json"
timeline_path = "../ag_trafik_projesi/outputs/attack_timeline.json"
data_path = "../ag_trafik_projesi/outputs/cleaned_data.csv"

metrics = {"RandomForest": {"Accuracy": 0.0}}
timeline_data = []
df_data = pd.DataFrame()

if os.path.exists(metrics_path):
    with open(metrics_path, "r") as f: metrics = json.load(f)
if os.path.exists(timeline_path):
    with open(timeline_path, "r") as f: timeline_data = json.load(f)
if os.path.exists(data_path):
    df_data = pd.read_csv(data_path)

# Calculate Stats
total_flows = len(df_data) if not df_data.empty else 0
detected_attacks = sum([len(t["Attack_Events"]) for t in timeline_data])
active_entities = len(timeline_data)

# KPI Cards
st.subheader("System Status Overview")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f'<div class="metric-container"><p>Total Flows Analyzed</p><h2>{total_flows:,}</h2></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="metric-container metric-critical"><p>Detected Attacks</p><h2>{detected_attacks}</h2></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-container metric-warn"><p>Active Attackers</p><h2>{active_entities}</h2></div>', unsafe_allow_html=True)
with col4:
    best_model = max(metrics.keys(), key=lambda k: metrics.get(k, {}).get("Accuracy", 0)) if metrics else "N/A"
    acc = metrics.get(best_model, {}).get("Accuracy", 0)
    st.markdown(f'<div class="metric-container"><p>Active Engine ({best_model})</p><h2>{acc:.2%}</h2></div>', unsafe_allow_html=True)

st.divider()

# --- NETWORK TRAFFIC TRENDS (AREA CHART) ---
st.subheader(":material/monitoring: Network Throughput (Live Simulation)")
import plotly.graph_objects as go
import numpy as np

# Generate synthetic time-series data to simulate normal vs attack traffic
time_steps = np.arange(100)
# Normal background noise
base_inbound = np.random.normal(150, 20, 100)
base_outbound = np.random.normal(100, 15, 100)

# Simulate Attack Spikes (e.g., at t=30, t=65, and an ongoing one at t=90)
base_inbound[25:35] += np.hanning(10) * 800  # PortScan spike
base_outbound[25:35] += np.hanning(10) * 200

base_inbound[60:70] += np.hanning(10) * 1200 # BruteForce spike
base_outbound[60:70] += np.hanning(10) * 600

base_inbound[85:] += np.linspace(0, 3000, 15) # Ongoing DDoS spike
base_outbound[85:] += np.linspace(0, 1500, 15)

fig_area = go.Figure()
fig_area.add_trace(go.Scatter(
    x=time_steps, y=base_inbound, fill='tozeroy',
    mode='lines', line=dict(color='#d29922', width=2),
    name='Inbound Traffic (KB/s)',
    fillcolor='rgba(210, 153, 34, 0.3)'
))
fig_area.add_trace(go.Scatter(
    x=time_steps, y=base_outbound, fill='tozeroy',
    mode='lines', line=dict(color='#58a6ff', width=2),
    name='Outbound Traffic (KB/s)',
    fillcolor='rgba(88, 166, 255, 0.3)'
))

fig_area.update_layout(
    plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='#c9d1d9'),
    xaxis=dict(showgrid=True, gridcolor='#1f1f1f', showticklabels=False, title="Time (Last 60 seconds)"),
    yaxis=dict(showgrid=True, gridcolor='#1f1f1f', title="Throughput"),
    height=350,
    margin=dict(l=0, r=0, t=30, b=0),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
st.plotly_chart(fig_area, width='stretch')

st.divider()

# --- AI INCIDENT SUMMARY PANEL ---
st.subheader(":material/neurology: AI Incident Summary")
if timeline_data:
    # Select the attacker with the most events
    top_attacker = max(timeline_data, key=lambda x: len(x["Attack_Events"]))
    attacker_id = top_attacker["Attacker_Identity"]
    events = top_attacker["Attack_Events"]
    
    with st.spinner("AI Analyst is generating threat intelligence report..."):
        time.sleep(0.5) # Simulate slight typing delay for effect
        narrative = generate_threat_narrative(attacker_id, events)
        attack_types = set([e.get("PredictedLabel") for e in events if e.get("PredictedLabel") != "BENIGN"])
        mitigations = generate_mitigation_suggestions(attack_types)
        
    st.markdown(f"""
    <div class="ai-panel">
        <h4 style="display:flex; align-items:center;">
            <span class="material-symbols-rounded" style="color:#f85149; margin-right:8px;">warning</span> 
            Priority Alert: {attacker_id}
        </h4>
        <p><b>AI Analyst Narrative:</b> {narrative}</p>
        <p><b>Recommended Mitigations:</b></p>
        <ul>
            {''.join([f'<li>{m}</li>' for m in mitigations])}
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    report_md = generate_report_markdown(attacker_id, events, narrative, mitigations)
    st.download_button(
        label=":material/download: Download Automated Threat Report",
        data=report_md,
        file_name=f"Threat_Report_{attacker_id}.md",
        mime="text/markdown"
    )
else:
    st.info("No active threats detected to summarize.")

st.divider()

col_a, col_b = st.columns([1, 1])

with col_a:
    st.markdown("""
    <div class="recent-alerts">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1f1f1f; padding-bottom: 10px;">
            <h3 style="margin: 0; display:flex; align-items:center;">
                <span class="material-symbols-rounded" style="margin-right:8px; color:#58a6ff;">shield</span> 
                Recent Alerts
            </h3>
            <span style="background: #f85149; color: white; padding: 3px 8px; border-radius: 12px; font-weight: bold; font-size: 12px;">3 Alerts</span>
        </div>
        <p style="color: #8b949e; font-size: 14px;">Security incidents requiring attention</p>
        <ul style="list-style-type: none; padding-left: 0;">
            <li style="padding: 10px 0; border-bottom: 1px solid #1f1f1f; display:flex; align-items:center;">
                <span class="material-symbols-rounded" style="color: #f85149; margin-right: 8px;">error</span>
                <span style="flex:1;">DDoS Attack detected on Ext-Interface (ATTACKER_001)</span>
                <span style="color: #8b949e; font-size:12px;">Just now</span>
            </li>
            <li style="padding: 10px 0; border-bottom: 1px solid #1f1f1f; display:flex; align-items:center;">
                <span class="material-symbols-rounded" style="color: #d29922; margin-right: 8px;">warning</span>
                <span style="flex:1;">BruteForce Attempts from ATTACKER_003</span>
                <span style="color: #8b949e; font-size:12px;">2m ago</span>
            </li>
            <li style="padding: 10px 0; display:flex; align-items:center;">
                <span class="material-symbols-rounded" style="color: #58a6ff; margin-right: 8px;">info</span>
                <span style="flex:1;">PortScan Activity from ATTACKER_005</span>
                <span style="color: #8b949e; font-size:12px;">15m ago</span>
            </li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown("""
    <div style="margin-top: 1rem;">
        <div class="terminal-header">
            <span>>_ IDS Terminal</span>
            <span>
                <span class="material-symbols-rounded" style="font-size:18px; margin-left:8px; cursor:pointer;">fullscreen</span>
                <span class="material-symbols-rounded" style="font-size:18px; margin-left:8px; cursor:pointer;">download</span>
                <span class="material-symbols-rounded" style="font-size:18px; margin-left:8px; cursor:pointer;">delete</span>
            </span>
        </div>
        <div class="ids-terminal">
Connected to IDS WebSocket server...
> Initializing ML Detection Engine v2.1
> Analyzing flow batch [1,024 packets]
> STATUS: Normal traffic baseline confirmed.
> Analyzing flow batch [4,512 packets]
<span style="color:#d29922;">> WARNING: Traffic anomaly detected (StdDev > 3.0)</span>
<span style="color:#f85149;">> THREAT DETECTED: BruteForce signature match (ATTACKER_003)</span>
> Forwarding alert to SOC Dashboard...
> Alert dispatched successfully.
> Analyzing flow batch [8,192 packets]
<span style="color:#f85149;">> CRITICAL: Volumetric saturation attack (DDoS)</span>
> Applying automatic rate limiting rules...
> WebSocket connection stable.
<span class="cursor" style="animation: blink 1s step-end infinite;">█</span>
        </div>
    </div>
    <style>
    @keyframes blink { 50% { opacity: 0; } }
    </style>
    """, unsafe_allow_html=True)
        
st.markdown("---")
st.markdown("*Cyber Threat Intelligence Platform - University Graduation Project*")
