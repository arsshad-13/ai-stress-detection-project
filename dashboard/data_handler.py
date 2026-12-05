import pandas as pd
from datetime import datetime

LOG_PATH = "stress_logs.csv"

def load_data():
    try:
        return pd.read_csv(LOG_PATH, parse_dates=["Timestamp"])
    except:
        return pd.DataFrame(columns=["Timestamp", "Facial", "Voice", "Typing", "Emotion"])

def append_data(facial, voice, typing, emotion):
    df = load_data()
    new_row = {
        "Timestamp": datetime.now(),
        "Facial": facial,
        "Voice": voice,
        "Typing": typing,
        "Emotion": emotion
    }
    df = df.append(new_row, ignore_index=True)
    df.to_csv(LOG_PATH, index=False)

def clear_data():
    pd.DataFrame(columns=["Timestamp", "Facial", "Voice", "Typing", "Emotion"]).to_csv(LOG_PATH, index=False)
