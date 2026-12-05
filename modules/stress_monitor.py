import pandas as pd

def read_latest_data():
    try:
        df = pd.read_csv("reports/stress_report.csv", parse_dates=["Timestamp"])
        return df
    except:
        return pd.DataFrame(columns=["Timestamp", "Facial Stress", "Voice Stress", "Typing Stress", "Detected Emotion"])
