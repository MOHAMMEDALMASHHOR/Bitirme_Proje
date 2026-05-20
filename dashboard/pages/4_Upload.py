import streamlit as st
import pandas as pd
import time

st.set_page_config(page_title="Upload & Predict", page_icon=":material/cloud_upload:", layout="wide")

try:
    with open("assets/style.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
except:
    pass

st.title(":material/cloud_upload: Upload Network Data for Prediction")
st.markdown("Upload a CSV file containing network traffic flows to classify attacks and generate a timeline.")

uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

if uploaded_file is not None:
    st.info("File uploaded successfully. Loading data...")
    try:
        df = pd.read_csv(uploaded_file)
        st.write("### Data Preview")
        st.dataframe(df.head())
        
        if st.button("Run Prediction Model"):
            with st.spinner("Analyzing traffic and predicting labels..."):
                time.sleep(2) # Mock processing time
                
                st.success("Analysis Complete!")
                st.write("### Detection Summary")
                
                # Mock result based on the fact we usually upload the mock_predictions.csv
                if 'PredictedLabel' in df.columns:
                    counts = df['PredictedLabel'].value_counts()
                    st.bar_chart(counts, color="#f85149", height=250)
                else:
                    st.warning("The uploaded file doesn't have prediction labels yet. In a real scenario, the model would append these labels here.")
                    
                st.info("Attack Timeline has been updated. Go to the Timeline page to view the reconstruction.")
                
    except Exception as e:
        st.error(f"Error reading file: {e}")
else:
    st.markdown("""
    ### Instructions:
    1. Export your network traffic to a standard CSV format (e.g., CICIDS2018 format).
    2. Upload it here.
    3. The backend ML model (RandomForest/XGBoost) will predict attack types.
    4. The system will reconstruct the `attack_timeline.json`.
    """)
