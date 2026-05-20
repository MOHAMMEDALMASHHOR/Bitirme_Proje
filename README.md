# AI-Enhanced Cyber Threat Intelligence & SOC Dashboard 🛡️🧠

<p align="center">
  <em>An advanced, AI-driven Security Operation Center (SOC) ecosystem designed for real-time network traffic analysis, attack reconstruction, and threat intelligence.</em>
</p>

---

## 🚀 Overview

Traditional Intrusion Detection Systems (IDS) often generate isolated alerts without context. This project solves that problem by not only detecting attacks via Machine Learning but also **reconstructing the attacker's timeline (Kill Chain)** into a coherent narrative.

This project features:
- **ML Detection Engine**: Random Forest / XGBoost models trained on network packet flows.
- **AI Narrative Generator**: Automatically translates raw attack data into human-readable threat intelligence reports.
- **Web SOC Dashboard (Streamlit)**: A sleek, Matte Dark 3D-enabled dashboard featuring a **Global 3D Threat Map**.
- **Mobile SOC Companion (React Native)**: An Expo-based mobile app for on-the-go SOC analysts to monitor real-time network throughput and push notifications.

## ✨ Key Features

*   **🌍 3D Global Threat Map:** A highly interactive, dark-mode 3D globe plotting simulated GeoIP attack vectors in real-time.
*   **⏱️ Chronological Attack Timeline:** Visualizes horizontal attack progression mapping to MITRE ATT&CK and Kill Chain phases.
*   **🤖 AI Analyst Chatbot:** Integrated AI assistant that can answer questions regarding the detected threats and suggest mitigation strategies.
*   **📊 Live Network Throughput:** Animated Line Charts (Web & Mobile) simulating current network bandwidth and spikes during volumetric (DDoS) attacks.
*   **📱 Mobile App Integration:** Fully functional React Native app with real-time alerts, AI summaries, and attack investigation modals.

## 🛠️ Technology Stack

| Component | Technologies Used |
| :--- | :--- |
| **Data Processing & ML** | Python, Pandas, Scikit-Learn, XGBoost |
| **Generative AI** | Google Gemini / OpenAI (LLM for Narratives & Chat) |
| **Web Dashboard** | Streamlit, Plotly, PyDeck (3D Maps) |
| **Mobile App** | React Native, Expo, React Native Chart Kit, Vector Icons |

## ⚙️ Installation & Usage

### 1. Web Dashboard (Streamlit)
```bash
# Navigate to the dashboard directory
cd dashboard

# Install requirements (make sure pandas, streamlit, plotly, pydeck are installed)
pip install -r requirements.txt

# Run the SOC Dashboard
streamlit run app.py
```
> The dashboard will be available at `http://localhost:8501`.

### 2. Mobile App (Expo)
```bash
# Navigate to the mobile app directory
cd mobile_app

# Install dependencies
npm install

# Start the Expo Server
npx expo start
```
> Scan the QR code using the **Expo Go** app on iOS or Android to run it locally, or generate an APK using `eas build -p android`.

## 🖼️ Screenshots

*(Add screenshots of your 3D Map, Web Dashboard, and Mobile App here)*

## 🎓 Academic Context
This project was developed as a University Graduation Project (Bitirme Projesi). It demonstrates the transition from traditional classification metrics to modern, actionable Cyber Threat Intelligence (CTI).

## 📜 License
MIT License - Free for educational and research purposes.
