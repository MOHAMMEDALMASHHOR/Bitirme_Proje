import streamlit as st
import pydeck as pdk
import pandas as pd
import numpy as np

st.set_page_config(page_title="Global Threat Map", page_icon=":material/public:", layout="wide")

custom_css = """
<style>
body { background-color: #000000; color: #e5e5e5; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title(":material/public: 3D Global Threat Map")
st.markdown("Live visualization of attack origins tracking targeted IP spaces globally. You can pan, zoom, and rotate (Right-Click + Drag) the 3D globe.")

# Target is Turkey (Istanbul approx)
TARGET_LAT = 41.0082
TARGET_LON = 28.9784

ATTACKERS = [
    {"origin": "ATTACKER_001", "lat": 55.7558, "lon": 37.6173, "city": "Moscow, RU", "type": "DDoS", "color": [248, 81, 73, 200]},
    {"origin": "ATTACKER_002", "lat": 39.9042, "lon": 116.4074, "city": "Beijing, CN", "type": "BENIGN", "color": [63, 185, 80, 200]},
    {"origin": "ATTACKER_003", "lat": 38.9072, "lon": -77.0369, "city": "Washington, US", "type": "BruteForce", "color": [210, 153, 34, 200]},
    {"origin": "ATTACKER_004", "lat": -23.5505, "lon": -46.6333, "city": "Sao Paulo, BR", "type": "PortScan", "color": [88, 166, 255, 200]},
    {"origin": "ATTACKER_005", "lat": 51.5074, "lon": -0.1278, "city": "London, UK", "type": "PortScan", "color": [88, 166, 255, 200]},
    {"origin": "ATTACKER_006", "lat": 28.6139, "lon": 77.2090, "city": "New Delhi, IN", "type": "DDoS", "color": [248, 81, 73, 200]},
]

# Generate multiple streams/arcs
arc_data = []
for att in ATTACKERS:
    num_arcs = 15 if att["type"] == "DDoS" else (8 if att["type"] == "BruteForce" else 3)
    for i in range(num_arcs):
        arc_data.append({
            "sourcePosition": [att["lon"] + np.random.uniform(-2, 2), att["lat"] + np.random.uniform(-2, 2)],
            "targetPosition": [TARGET_LON, TARGET_LAT],
            "color": att["color"],
            "attacker": att["origin"],
            "type": att["type"],
            "city": att["city"]
        })

df_arcs = pd.DataFrame(arc_data)

# Create layers
arc_layer = pdk.Layer(
    "ArcLayer",
    data=df_arcs,
    get_source_position="sourcePosition",
    get_target_position="targetPosition",
    get_source_color="color",
    get_target_color=[255, 255, 255, 255],
    get_width=2,
    pickable=True,
    auto_highlight=True
)

target_layer = pdk.Layer(
    "ScatterplotLayer",
    data=pd.DataFrame([{"lon": TARGET_LON, "lat": TARGET_LAT, "name": "SOC HQ (Target)"}]),
    get_position=["lon", "lat"],
    get_color=[255, 255, 255, 255],
    get_radius=200000,
    pickable=True
)

origin_layer = pdk.Layer(
    "ScatterplotLayer",
    data=pd.DataFrame(ATTACKERS),
    get_position=["lon", "lat"],
    get_color="color",
    get_radius=300000,
    pickable=True
)

view_state = pdk.ViewState(
    latitude=35.0,
    longitude=20.0,
    zoom=1.2,
    pitch=50,
    bearing=15
)

st.pydeck_chart(pdk.Deck(
    map_style="mapbox://styles/mapbox/dark-v10",
    initial_view_state=view_state,
    layers=[arc_layer, origin_layer, target_layer],
    tooltip={"text": "Origin: {city} ({attacker})\nAttack Type: {type}"}
))

st.markdown("---")
st.markdown("### Threat Legend")
col1, col2, col3, col4 = st.columns(4)
col1.markdown("<span style='color:#f85149; font-size:24px;'>●</span> **DDoS** (Critical Volume)", unsafe_allow_html=True)
col2.markdown("<span style='color:#d29922; font-size:24px;'>●</span> **BruteForce** (High Rate)", unsafe_allow_html=True)
col3.markdown("<span style='color:#58a6ff; font-size:24px;'>●</span> **PortScan** (Reconnaissance)", unsafe_allow_html=True)
col4.markdown("<span style='color:#3fb950; font-size:24px;'>●</span> **Normal** (Baseline)", unsafe_allow_html=True)
