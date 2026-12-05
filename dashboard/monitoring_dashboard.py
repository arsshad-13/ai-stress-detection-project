import streamlit as st
import pandas as pd
import datetime
import json
import os
import altair as alt
from streamlit_autorefresh import st_autorefresh
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase, WebRtcMode
from fer import FER
import av
import random

st.set_page_config(page_title="Stress Monitoring Dashboard", layout="wide")
DATA_PATH = "live_stress_data.json"

st.title("🧠 Real-Time Stress Monitoring Dashboard")

# Sidebar
with st.sidebar:
    st.header("📅 Filters")
    selected_date = st.date_input("Date", datetime.date.today())
    selected_minutes = st.slider("⏰ Time Window (minutes)", 5, 60, 15)

    st.header("🔄 Auto-Refresh")
    auto_refresh = st.checkbox("Refresh every 3 seconds", value=True)
    if auto_refresh:
        st_autorefresh(interval=3000, key="data_refresh")

    st.header("⚙️ Actions")
    export = st.button("📥 Export PDF Report")
    clear = st.button("🧹 Clear All Data")

# -----------------------------
# Webcam Facial Emotion Monitoring
# -----------------------------
st.markdown("### 🎥 Live Facial Emotion Monitoring")

if "realtime_data" not in st.session_state:
    st.session_state["realtime_data"] = []

class EmotionDetector(VideoTransformerBase):
    def __init__(self):
        self.detector = FER()

    def transform(self, frame):
        img = frame.to_ndarray(format="bgr24")
        result = self.detector.detect_emotions(img)
        if result:
            top_emotion, score = self.detector.top_emotion(img)
            timestamp = datetime.datetime.now()
            facial_score = self.get_stress_score(top_emotion)
            voice_score = self.simulate_voice_stress()
            typing_score = self.simulate_typing_stress()
            overall_stress = round((facial_score + voice_score + typing_score) / 3, 2)

            record = {
                "timestamp": str(timestamp),
                "facial_score": round(facial_score, 2),
                "voice_score": round(voice_score, 2),
                "typing_score": round(typing_score, 2),
                "stress_score": overall_stress
            }

            st.session_state["realtime_data"].append(record)
            self.save_data(record)

        return img

    def get_stress_score(self, emotion):
        mapping = {
            "angry": 0.9,
            "disgust": 0.8,
            "fear": 0.85,
            "sad": 0.7,
            "neutral": 0.3,
            "surprise": 0.4,
            "happy": 0.1
        }
        return mapping.get(emotion, 0.5)

    def simulate_voice_stress(self):
        return random.uniform(0.2, 0.8)

    def simulate_typing_stress(self):
        return random.uniform(0.1, 0.7)

    def save_data(self, record):
        existing_data = []
        if os.path.exists(DATA_PATH):
            with open(DATA_PATH, "r") as f:
                existing_data = json.load(f)
        existing_data.append(record)
        with open(DATA_PATH, "w") as f:
            json.dump(existing_data, f, indent=2)

# Start webcam automatically
webrtc_streamer(
    key="camera",
    mode=WebRtcMode.SENDRECV,
    video_transformer_factory=EmotionDetector,
    media_stream_constraints={"video": True, "audio": False},
)

# -----------------------------
# Load and Display Data
# -----------------------------
if os.path.exists(DATA_PATH):
    with open(DATA_PATH, "r") as f:
        data = json.load(f)
    df = pd.DataFrame(data)
else:
    df = pd.DataFrame(columns=["timestamp", "facial_score", "voice_score", "typing_score", "stress_score"])

# Filter by time and date
if not df.empty:
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df[df["timestamp"].dt.date == selected_date]
    cutoff = datetime.datetime.now() - datetime.timedelta(minutes=selected_minutes)
    df = df[df["timestamp"] > cutoff]

# Metrics
if not df.empty:
    avg_stress = df["stress_score"].mean()
    max_stress = df["stress_score"].max()
    min_stress = df["stress_score"].min()
else:
    avg_stress = max_stress = min_stress = 0.0

col1, col2, col3 = st.columns(3)
col1.metric("🔺 Avg Stress", f"{avg_stress:.2f}")
col2.metric("🔴 Peak Stress", f"{max_stress:.2f}")
col3.metric("🟢 Low Stress", f"{min_stress:.2f}")

# Main Graph
st.markdown("### 📈 Real-Time Stress Graph")
if not df.empty:
    st.line_chart(df.set_index("timestamp")[["facial_score", "voice_score", "typing_score", "stress_score"]])
else:
    st.info("⏳ Waiting for real-time stress data...")

# Breakdown
st.markdown("### 📊 Stress Category Breakdown")
if not df.empty:
    st.write("**Facial Stress**")
    st.line_chart(df.set_index("timestamp")["facial_score"])
    st.write("**Voice Stress**")
    st.line_chart(df.set_index("timestamp")["voice_score"])
    st.write("**Typing Stress**")
    st.line_chart(df.set_index("timestamp")["typing_score"])

# Table
st.markdown("### 🧾 Stress Data Table")
if not df.empty:
    st.dataframe(df[["timestamp", "facial_score", "voice_score", "typing_score", "stress_score"]])

# Alerts
st.markdown("### 🚨 Stress Alerts")
if max_stress > 0.7:
    st.error("🚨 High Stress Alert: Immediate action may be needed.")
elif avg_stress > 0.5:
    st.warning("⚠️ Moderate stress detected.")
elif not df.empty:
    st.success("✅ User appears calm.")
else:
    st.info("No stress data to analyze.")

# Actions
if export:
    st.info("📥 PDF Export will be added soon!")

if clear:
    if os.path.exists(DATA_PATH):
        os.remove(DATA_PATH)
    st.success("✅ Data cleared successfully.")
    st.experimental_rerun()

# Navigation
st.markdown("---")
if st.button("🏠 Return to Dashboard"):
    st.markdown("""<meta http-equiv="refresh" content="0; url='http://localhost:5001/dashboard'" />""", unsafe_allow_html=True)
