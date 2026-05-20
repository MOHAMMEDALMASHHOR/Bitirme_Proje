import streamlit as st
import pandas as pd
import random
import textwrap

st.set_page_config(page_title="Packet Inspection", page_icon=":material/search:", layout="wide")

# Custom Glassmorphic CSS
custom_css = """
<style>
body { background-color: #000000; color: #e5e5e5; }
.hex-dump {
    font-family: "Courier New", Courier, monospace;
    font-size: 12px;
    background: #050505;
    border: 1px solid #1f1f1f;
    padding: 10px;
    border-radius: 5px;
    color: #58a6ff;
    white-space: pre-wrap;
}
.packet-info {
    background: #121212;
    border: 1px solid #1f1f1f;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title(":material/search: Packet Inspection & Traffic Flow Simulation")
st.markdown("Select a captured flow to drill down into simulated packet payloads and OSI layer analysis.")

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("../ag_trafik_projesi/outputs/cleaned_data.csv")
        return df.sample(n=min(1000, len(df)), random_state=42) # Take sample for UI speed
    except Exception as e:
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.error("No network data found.")
else:
    st.sidebar.header("Traffic Filter")
    attack_types = df['PredictedLabel'].unique()
    selected_type = st.sidebar.selectbox("Filter by Attack Type", options=["All"] + list(attack_types))
    
    if selected_type != "All":
        filtered_df = df[df['PredictedLabel'] == selected_type]
    else:
        filtered_df = df
        
    st.subheader("Captured Network Flows")
    # Show a smaller subset for the table
    st.dataframe(filtered_df[['Timestamp', 'Protocol', 'Dst Port', 'Flow Duration', 'PredictedLabel']].head(100), use_container_width=True)
    
    st.divider()
    
    st.subheader("Deep Packet Inspection (Simulation)")
    selected_index = st.selectbox("Select Flow to Inspect (Index)", options=filtered_df.index[:50])
    
    if selected_index is not None:
        row = filtered_df.loc[selected_index]
        label = row['PredictedLabel']
        
        # Generate Fake Hex Dump
        hex_chars = "0123456789ABCDEF"
        hex_dump = ""
        for i in range(16):
            offset = f"{i*16:04X}"
            hex_bytes = " ".join(["".join(random.choices(hex_chars, k=2)) for _ in range(16)])
            ascii_repr = "".join([chr(random.randint(32, 126)) if random.random() > 0.3 else "." for _ in range(16)])
            hex_dump += f"{offset}  {hex_bytes}  |{ascii_repr}|\n"
            
        # Simulated Payload decoding based on attack
        payload_decode = "Standard Encrypted Traffic (TLS v1.2)"
        if label == "BruteForce":
            payload_decode = "Protocol: SSHv2\nAttempt: LOGIN\nUser: root\nAuth: Failed"
        elif label == "PortScan":
            payload_decode = "Protocol: TCP\nFlags: [SYN]\nSeq: 0\nWindow: 1024\nAnalysis: Aggressive SYN sweep detected."
        elif label == "DDoS":
            payload_decode = "Protocol: UDP/HTTP\nPayload size: 1460 bytes\nAnalysis: High volume traffic pointing to saturation attack."
            
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown(f"""
            <div class="packet-info">
                <h4>Flow Headers (L4)</h4>
                <b>Timestamp:</b> {row.get('Timestamp', 'N/A')}<br/>
                <b>Protocol:</b> {row.get('Protocol', 'N/A')}<br/>
                <b>Destination Port:</b> {row.get('Dst Port', 'N/A')}<br/>
                <b>Duration:</b> {row.get('Flow Duration', 'N/A')} us<br/>
                <b>Classification:</b> <span style="color:#f85149">{label}</span>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="packet-info">
                <h4>Application Payload Analysis (L7)</h4>
                <pre style="color:#c9d1d9; background:transparent;">{payload_decode}</pre>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("#### Raw Hex Dump")
            st.markdown(f'<div class="hex-dump">{hex_dump}</div>', unsafe_allow_html=True)
