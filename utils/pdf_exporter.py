from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

def export_stress_report_to_pdf(report_data, output_path):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 14)
    c.drawString(30, height - 30, "🧠 AI Stress Detection Report")
    c.setFont("Helvetica", 10)
    c.drawString(30, height - 50, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Table headers
    y = height - 80
    c.setFont("Helvetica-Bold", 9)
    headers = ["Timestamp", "Facial", "Voice", "Typing", "Overall", "Emotion"]
    c.drawString(30, y, " | ".join(headers))
    y -= 20

    # Table rows
    c.setFont("Helvetica", 8)
    for row in report_data[-40:]:  # Limit to last 40 records
        try:
            line = f"{row['timestamp']} | {float(row['facial']):.2f} | {float(row['voice']):.2f} | {float(row['typing']):.2f} | {float(row['overall']):.2f} | {row['emotion']}"
        except Exception as e:
            line = str(row)
        c.drawString(30, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 8)

    c.save()
