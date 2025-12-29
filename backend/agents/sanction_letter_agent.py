import os
from datetime import datetime
try:
    from fpdf import FPDF
except ImportError:
    from fpdf2 import FPDF


class SanctionLetterAgent:
    def __init__(self, output_dir: str = "backend/static/sanctions"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_sanction_letter(self, profile: dict, amount: int, tenure_months: int, emi: float) -> str:
        filename = f"sanction_{profile.get('customer_id')}_{int(datetime.utcnow().timestamp())}.pdf"
        path = os.path.join(self.output_dir, filename)

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(0, 10, txt="Sanction Letter", ln=1)
        pdf.ln(5)
        pdf.multi_cell(0, 8, txt=f"Dear {profile.get('name')},\n\nWe are pleased to inform you that your loan of {amount} has been provisionally sanctioned for a tenure of {tenure_months} months. The EMI will be {emi} per month. This sanction is subject to final documentation and verification.")
        pdf.ln(5)
        pdf.cell(0, 8, txt="Regards,\nProject Silk AI - Lending Team")
        pdf.output(path)

        return f"/static/sanctions/{filename}"
