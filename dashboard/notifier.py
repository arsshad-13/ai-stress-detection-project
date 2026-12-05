import streamlit as st
import winsound

def trigger_alert():
    st.warning("⚠️ High stress detected!")
    duration = 500  # milliseconds
    freq = 1000     # Hz
    winsound.Beep(freq, duration)
