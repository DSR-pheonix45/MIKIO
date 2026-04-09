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
    
    scores_res = requests.get(f"http://localhost:8000/scores/{selected_session}")
    if scores_res.status_code == 200:
        scores_data = scores_res.json()
        with col1:
            st.subheader("📊 Attentiveness Scoreboard")
            if scores_data:
                df = pd.DataFrame.from_dict(scores_data, orient='index')
                df = df.reset_index().rename(columns={
                    'index': 'Name', 
                    'score': 'Attention %', 
                    'dominant_expression': 'Vibe',
                    'distractions': 'Distraction Times'
                })
                # Safety check for column names
                if 'distractions' in df.columns:
                    df['Distraction Times'] = df['distractions'].apply(lambda x: ", ".join([d['time'] for d in x]) if isinstance(x, list) else "")
                    df = df.drop(columns=['distractions'])
                
                st.table(df)
                
                # Attentiveness Chart
                if 'Attention %' in df.columns:
                    st.bar_chart(df.set_index('Name')['Attention %'])
            else:
                st.write("Tracking initial data...")
        
        with col2:
            st.subheader("📸 Distraction Gallery")
            if scores_data:
                for name, details in scores_data.items():
                    if details.get('distractions'):
                        st.markdown(f"### {name}")
                        cols = st.columns(3)
                        for i, dist in enumerate(details['distractions']):
                            with cols[i % 3]:
                                if dist.get('img'):
                                    st.image(dist['img'], caption=dist['time'], use_container_width=True)
                                else:
                                    st.caption(f"Distracted at {dist['time']}")
            else:
                st.info("Gallery will appear as soon as distraction is detected.")
    else:
        st.error("Could not fetch scores for this session.")
            

st.sidebar.title("Help")
st.sidebar.markdown("""
1. Open Google Meet.
2. Join your lecture.
3. Use the **MIKIO Extension** to 'Start Monitoring'.
4. Keep your camera on for the best results!
""")
