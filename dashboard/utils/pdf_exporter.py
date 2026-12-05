from fpdf import FPDF

def export_stress_report_to_pdf(data, filename="stress_report.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="AI-Powered Stress Detection Report", ln=True, align='C')
    pdf.ln(10)

    for entry in data:
        timestamp = entry.get("timestamp", "")
        facial = entry.get("facial", 0)
        voice = entry.get("voice", 0)
        typing = entry.get("typing", 0)
        overall = entry.get("overall", 0)
        pdf.cell(200, 10, txt=f"{timestamp} | Facial: {facial:.2f} | Voice: {voice:.2f} | Typing: {typing:.2f} | Overall: {overall:.2f}", ln=True)

    pdf.output(filename)
