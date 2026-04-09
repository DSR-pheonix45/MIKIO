import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(page_title="MIKIO - Lecture Companion", layout="wide")

st.title("🎓 MIKIO: Your AI Lecture Helper")
st.markdown("---")

# Refresh button
if st.button("🔄 Refresh Data"):
    st.rerun()

# Get Sessions
try:
    response = requests.get("http://localhost:8000/sessions")
    sessions = response.json()
except:
    st.error("Could not connect to MIKIO server. Please make sure server.py is running.")
    sessions = []

if not sessions:
    st.info("No active or past sessions found. Start a meeting in Google Meet with the MIKIO extension.")
else:
    selected_session = st.selectbox("Select Meeting Session", sessions)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📊 Attentiveness Scoreboard")
        scores_res = requests.get(f"http://localhost:8000/scores/{selected_session}")
        if scores_res.status_code == 200:
            scores_data = scores_res.json()
            if scores_data:
                df = pd.DataFrame.from_dict(scores_data, orient='index')
                df = df.reset_index().rename(columns={
                    'index': 'Name', 
                    'score': 'Attention %', 
                    'dominant_expression': 'Vibe',
                    'distractions': 'Distraction Times'
                })
                # Safety check for column names
                if 'Distraction Times' in df.columns:
                    df['Distraction Times'] = df['Distraction Times'].apply(lambda x: ", ".join(x[-5:]) if isinstance(x, list) else "")
                
                st.table(df)
                
                # Attentiveness Chart
                if 'Attention %' in df.columns:
                    st.bar_chart(df.set_index('Name')['Attention %'])
            else:
                st.write("Tracking initial data...")
        else:
            st.error("Could not fetch scores for this session.")
            
    with col2:
        st.subheader("📝 Minutes of Meeting (MOM)")
        # In a real app, we might need a button to "Finalize and Generate MOM"
        # but here we show what we have.
        session_info_res = requests.get(f"http://localhost:8000/scores/{selected_session}")
        # Actually I need an endpoint for the MOM specifically if it's stored.
        # For now, let's just use the server's internal state.
        
        st.info("MOM will appear here once the meeting is ended via the extension.")
        # placeholder for summary
        # summary = requests.get(...)
        # st.write(summary)

st.sidebar.title("Help")
st.sidebar.markdown("""
1. Open Google Meet.
2. Join your lecture.
3. Use the **MIKIO Extension** to 'Start Monitoring'.
4. Keep your camera on for the best results!
""")
