import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime

def generate_payslip(payroll: dict, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    filename = f"payslip_{payroll['user_id']}_{payroll['month']}.pdf"
    path = os.path.join(out_dir, filename)
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica", 12)
    left = 50
    top = 800
    c.drawString(left, top, f"Payslip for {payroll['month']}")
    top -= 30
    c.drawString(left, top, f"Employee ID: {payroll['user_id']}")
    top -= 20
    c.drawString(left, top, f"Gross Amount: {payroll['gross_amount']:.2f}")
    top -= 20
    c.drawString(left, top, f"Taxes: {payroll['taxes']:.2f}")
    top -= 20
    c.drawString(left, top, f"Net Amount: {payroll['net_amount']:.2f}")
    top -= 20
    c.drawString(left, top, f"Generated at: {datetime.utcnow().isoformat()}")
    c.save()
    return path
