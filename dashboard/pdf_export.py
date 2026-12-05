# utils/pdf_exporter.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

def export_stress_report_to_pdf(data, output_path):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica", 12)

    c.drawString(30, height - 30, f"📄 Stress Report")
    c.drawString(30, height - 50, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    y = height - 80
    headers = ["Timestamp", "Facial", "Voice", "Typing", "Overall", "Emotion"]
    c.setFont("Helvetica-Bold", 10)
    c.drawString(30, y, " | ".join(headers))
    y -= 20

    c.setFont("Helvetica", 9)
    for row in data[-40:]:  # Show last 40 records to fit page
        try:
            text = f"{row['timestamp']} | {row['facial']:.2f} | {row['voice']:.2f} | {row['typing']:.2f} | {row['overall']:.2f} | {row['emotion']}"
        except:
            text = str(row)
        c.drawString(30, y, text)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 40
            c.setFont("Helvetica", 9)

    c.save()
