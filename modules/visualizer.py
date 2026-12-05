import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

class StressVisualizer:
    def __init__(self):
        self.data = pd.DataFrame(columns=["timestamp", "facial", "voice", "typing"])

    def add_stress_data(self, facial, voice, typing):
        now = datetime.now().strftime('%H:%M:%S')
        self.data.loc[len(self.data)] = [now, facial, voice, typing]

    def plot_stress_trends(self):
        if self.data.empty:
            print("No data to plot.")
            return

        plt.figure(figsize=(10, 5))
        for col in ["facial", "voice", "typing"]:
            plt.plot(self.data["timestamp"], self.data[col], label=f"{col.capitalize()} Stress")

        plt.title("Real-Time Stress Levels Over Time")
        plt.xlabel("Time")
        plt.ylabel("Stress Level")
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.grid(True)
        plt.show()

    def export_report(self, filename="reports/stress_report.csv"):
        self.data.to_csv(filename, index=False)
        print(f"Stress report exported to {filename}")