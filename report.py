from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
def create_pdf(app):
    document = SimpleDocTemplate(app, pagesize=letter)
    return document
def create_report():
    # Create a PDF document
    pdf_filename = "report.pdf"
    document = create_pdf(pdf_filename)

    # Sample data
    data =  [['id', 'username', 'email', 'password'],
            ['1','parth','parthmakadia@gmail.com','parth123'],
            ['2','pavan','pavanbhuvad@gmail.com','pavan45'],
            ['3','mohammed','palekarmohammed@gmail.com','mohammed19'],
            ['4','rasik01','rasik01@gmail.com','rasik01'],
            ['5','amey','ameychavan@gmail.com','ameya15']
            ]
    # Create a table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    # Create a sample style
    styles = getSampleStyleSheet()
    title = Paragraph("Users", styles['Title'])
    
    # Build the document
    elements = [title, table]
    document.build(elements)

    print(f"Report generated: {pdf_filename}")

# Run the report creation
create_report()
