import streamlit as st
import av
import cv2
import numpy as np
import threading
import time
import pandas as pd
from datetime import datetime
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase, AudioProcessorBase

from modules.facial_analysis import analyze_emotion
from modules.voice_analysis import analyze_voice_stress
from modules.typing_analysis import TypingMonitor

# Initialize Typing Monitor
typing_monitor = TypingMonitor()

# Setup CSV logging
LOG_FILE = "stress_logs.csv"
if not pd.io.common.file_exists(LOG_FILE):
    pd.DataFrame(columns=["timestamp", "facial_emotion", "facial_stress", "voice_stress", "typing_stress", "overall_stress"]).to_csv(LOG_FILE, index=False)

# Utility function
def log_stress_data(facial_emotion, facial_stress, voice_stress, typing_stress, overall_stress):
    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "facial_emotion": facial_emotion,
        "facial_stress": facial_stress,
        "voice_stress": voice_stress,
        "typing_stress": typing_stress,
        "overall_stress": overall_stress
    }
    df = pd.DataFrame([data])
    df.to_csv(LOG_FILE, mode='a', header=False, index=False)

# Video processor for facial emotion
class EmotionProcessor(VideoProcessorBase):
    def __init__(self):
        self.last_emotion = "neutral"
        self.last_stress = 0.0

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        emotion, stress_score = analyze_emotion(img)
        self.last_emotion = emotion
        self.last_stress = stress_score
        # Display emotion label on frame
        cv2.putText(img, f"{emotion} ({stress_score:.2f})", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        return av.VideoFrame.from_ndarray(img, format="bgr24")

# Audio processor for voice analysis
class VoiceProcessor(AudioProcessorBase):
    def __init__(self):
        self.last_stress = 0.0

    def recv(self, frame: av.AudioFrame) -> av.AudioFrame:
        audio_data = frame.to_ndarray()
        stress_score = analyze_voice_stress(audio_data)
        self.last_stress = stress_score
        return frame

# UI Layout
st.set_page_config(page_title="Video Call with Stress Monitoring", layout="wide")
st.title("🎥 Real-Time Video Call Stress Monitoring")

col1, col2 = st.columns(2)
with col1:
    st.subheader("👀 Facial Expression")
    video_ctx = webrtc_streamer(
        key="video",
        video_processor_factory=EmotionProcessor,
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True,
    )

with col2:
    st.subheader("🎤 Voice Stress")
    audio_ctx = webrtc_streamer(
        key="audio",
        audio_processor_factory=VoiceProcessor,
        media_stream_constraints={"video": False, "audio": True},
        async_processing=True,
    )

st.subheader("⌨️ Typing Behavior")
typing_placeholder = st.empty()

# Live typing input
with st.form("typing_form", clear_on_submit=True):
    typed_text = st.text_area("Start typing to simulate user input:", height=150)
    submitted = st.form_submit_button("Submit")

if submitted and typed_text.strip():
    typing_monitor.update_typing(typed_text)

# Monitoring Toggle
monitoring = st.checkbox("Enable Stress Monitoring", value=True)

# Background monitoring loop
def monitor_loop():
    while monitoring:
        if video_ctx and video_ctx.video_processor:
            emotion = video_ctx.video_processor.last_emotion
            facial_stress = video_ctx.video_processor.last_stress
        else:
            emotion, facial_stress = "neutral", 0.0

        if audio_ctx and audio_ctx.audio_processor:
            voice_stress = audio_ctx.audio_processor.last_stress
        else:
            voice_stress = 0.0

        typing_stress = typing_monitor.get_stress_level()

        overall_stress = round((facial_stress + voice_stress + typing_stress) / 3, 2)
        log_stress_data(emotion, facial_stress, voice_stress, typing_stress, overall_stress)

        # Live session update
        typing_placeholder.metric("📊 Overall Stress", overall_stress, delta=None)
        time.sleep(3)

# Start the monitoring thread
if monitoring:
    threading.Thread(target=monitor_loop, daemon=True).start()
