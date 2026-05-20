import streamlit as st
import json
import os
try:
    from ai_engine import chat_with_analyst
except ImportError:
    def chat_with_analyst(q, c): return "AI Engine not found."

st.set_page_config(page_title="SOC AI Chatbot", page_icon=":material/forum:", layout="wide")

# Custom Glassmorphic CSS
custom_css = """
<style>
body { background-color: #000000; color: #e5e5e5; }
.stChatMessage {
    background: #121212;
    border: 1px solid #1f1f1f;
    border-radius: 8px;
    padding: 10px;
    margin-bottom: 10px;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.title(":material/forum: Interactive SOC AI Chatbot")
st.markdown("Ask the AI analyst questions about the detected threats, attack progression, or mitigation strategies.")

# Load context data
timeline_path = "../ag_trafik_projesi/outputs/attack_timeline.json"
context = "No context available."
if os.path.exists(timeline_path):
    with open(timeline_path, "r") as f: 
        data = json.load(f)
        # Summarize context for the LLM
        attackers = [d['Attacker_Identity'] for d in data]
        context = f"Currently tracking {len(attackers)} attackers: {', '.join(attackers)}."

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your AI SOC Assistant. You can ask me about the current threats, Kill Chain phases, or specific attack paths."}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question (e.g., 'What happened before the impact phase?'):"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing threat intelligence..."):
            response = chat_with_analyst(prompt, context)
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
