from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path
from datetime import datetime

def generate_pdf_report(incidents):
    folder = Path("data/reports")
    folder.mkdir(parents=True, exist_ok=True)

    filename = folder / f"NetOpsX_Report_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    pdf = canvas.Canvas(str(filename), pagesize=A4)

    y = 800
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "NetOpsX - Network Incident Report")
    y -= 40

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}")
    y -= 35

    for incident in incidents:
        if y < 100:
            pdf.showPage()
            y = 800
            pdf.setFont("Helvetica", 10)

        lines = [
            f"Incident ID: {incident[0]}",
            f"Timestamp: {incident[1]}",
            f"Status: {incident[2]} | Severity: {incident[3]}",
            f"Issues: {incident[4]}",
            f"Recommendation: {incident[5]}",
            ""
        ]

        for line in lines:
            pdf.drawString(50, y, line[:110])
            y -= 16

    pdf.save()
    return str(filename)
