import streamlit as st
import json

st.set_page_config(page_title="JSON Viewer", page_icon="📄", layout="wide")

try:
    with open("assets/style.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
except:
    pass

st.title("📄 Raw Attack Timeline Output")
st.markdown("This page displays the generated `attack_timeline.json` which is the core output of the project.")

try:
    with open("../ag_trafik_projesi/outputs/attack_timeline.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        
    st.json(data, expanded=True)
except Exception as e:
    st.error(f"Could not load the JSON file. Ensure the ML pipeline has been run. Error: {e}")
