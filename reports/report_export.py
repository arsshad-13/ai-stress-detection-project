from fpdf import FPDF
from io import BytesIO

def export_pdf_report(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="AI-Powered Stress Detection Report", ln=True, align="C")

    for index, row in df.tail(10).iterrows():
        line = f"{row['Timestamp']} | Facial: {row['Facial Stress']} | Voice: {row['Voice Stress']} | Typing: {row['Typing Stress']} | {row['Detected Emotion']}"
        pdf.cell(200, 10, txt=line, ln=True)

    buffer = BytesIO()
    pdf.output(buffer)
    return buffer.getvalue()
