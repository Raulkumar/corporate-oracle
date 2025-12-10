from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_pdf(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "TechCorp Employee Benefits Guide 2024")
    
    # Body Text
    c.setFont("Helvetica", 12)
    y_position = 700
    
    policies = [
        "1. PAID TIME OFF (PTO):",
        "   - All full-time employees are granted exactly 20 days of PTO per year.",
        "   - PTO does not roll over to the next year.",
        "",
        "2. MEAL ALLOWANCE:",
        "   - Employees traveling for work receive a meal stipend of $50 per day.",
        "",
        "3. REMOTE WORK STIPEND:",
        "   - A one-time home office setup budget of $500 is available.",
        "",
        "4. WORKING HOURS:",
        "   - Standard working hours are 8 hours per day, Monday through Friday.",
        "   - Overtime is paid at 1.5x the hourly rate."
    ]
    
    for line in policies:
        c.drawString(100, y_position, line)
        y_position -= 20
        
    c.save()
    print(f"✅ Generated '{filename}' successfully.")

if __name__ == "__main__":
    create_pdf("benefits_manual.pdf")