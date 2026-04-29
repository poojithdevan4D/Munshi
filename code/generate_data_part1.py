"""
Munshi Synthetic Data Generator - Part 1
Generates realistic-looking CA firm documents for ONE client (Acme Trading Pvt Ltd)
to test the document ingestion pipeline.
"""

import os
import random
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# ------- CONFIGURATION -------
OUTPUT_DIR = r"C:\Munshi\data\sharma_associates\acme_trading"
CLIENT_NAME = "Acme Trading Pvt Ltd"
CLIENT_GSTIN = "07AABCA1234E1Z5"
CLIENT_PAN = "AABCA1234E"
CLIENT_ADDRESS = "Plot 42, Industrial Area Phase II, Naraina, New Delhi - 110028"
CA_FIRM = "Sharma & Associates, Chartered Accountants"
CA_FRN = "012345N"
CA_ADDRESS = "B-12, Connaught Place, New Delhi - 110001"

# ------- STYLES -------
styles = getSampleStyleSheet()
title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'],
                             fontSize=14, alignment=TA_CENTER, spaceAfter=12)
heading_style = ParagraphStyle('HeadingStyle', parent=styles['Heading2'],
                               fontSize=11, alignment=TA_LEFT, spaceAfter=8)
body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'],
                            fontSize=10, alignment=TA_LEFT, spaceAfter=6)


# ------- DOC 1: GSTR-3B Summary for Apr 2024 -------
def generate_gstr3b():
    filename = os.path.join(OUTPUT_DIR, "GSTR-3B_April_2024.pdf")
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("FORM GSTR-3B", title_style))
    story.append(Paragraph("Summary Return for the Tax Period: April 2024", body_style))
    story.append(Spacer(1, 12))

    info = [
        ["GSTIN:", CLIENT_GSTIN, "Legal Name:", CLIENT_NAME],
        ["Tax Period:", "April 2024", "Date of Filing:", "20-May-2024"],
        ["ARN:", "AA070524123456X", "Status:", "Filed"],
    ]
    t = Table(info, colWidths=[3*cm, 5*cm, 3*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
        ('BACKGROUND', (2,0), (2,-1), colors.lightgrey),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))

    story.append(Paragraph("3.1 Details of Outward Supplies and Inward Supplies Liable to Reverse Charge", heading_style))
    outward = [
        ["Nature of Supplies", "Total Taxable Value", "IGST", "CGST", "SGST", "Cess"],
        ["(a) Outward taxable supplies (other than zero rated)", "18,45,200.00", "0.00", "1,66,068.00", "1,66,068.00", "0.00"],
        ["(b) Outward taxable supplies (zero rated)", "0.00", "0.00", "0.00", "0.00", "0.00"],
        ["(c) Other outward supplies (Nil rated, exempted)", "0.00", "0.00", "0.00", "0.00", "0.00"],
        ["(d) Inward supplies (liable to reverse charge)", "0.00", "0.00", "0.00", "0.00", "0.00"],
        ["(e) Non-GST outward supplies", "0.00", "0.00", "0.00", "0.00", "0.00"],
    ]
    t = Table(outward, colWidths=[6*cm, 2.5*cm, 2*cm, 2*cm, 2*cm, 1.5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))

    story.append(Paragraph("4. Eligible ITC", heading_style))
    itc = [
        ["Details", "IGST", "CGST", "SGST", "Cess"],
        ["(A) ITC Available", "12,500.00", "98,420.00", "98,420.00", "0.00"],
        ["(B) ITC Reversed", "0.00", "0.00", "0.00", "0.00"],
        ["(C) Net ITC Available (A-B)", "12,500.00", "98,420.00", "98,420.00", "0.00"],
    ]
    t = Table(itc, colWidths=[6*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))

    story.append(Paragraph("6.1 Payment of Tax", heading_style))
    payment = [
        ["Description", "Tax Payable", "Paid Through ITC", "Paid in Cash", "Total Paid"],
        ["IGST", "0.00", "0.00", "0.00", "0.00"],
        ["CGST", "1,66,068.00", "98,420.00", "67,648.00", "1,66,068.00"],
        ["SGST", "1,66,068.00", "98,420.00", "67,648.00", "1,66,068.00"],
        ["Total", "3,32,136.00", "1,96,840.00", "1,35,296.00", "3,32,136.00"],
    ]
    t = Table(payment, colWidths=[3*cm, 3*cm, 3*cm, 3*cm, 3*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)

    doc.build(story)
    print(f"   Generated: {filename}")


# ------- DOC 2: GST Notice -------
def generate_gst_notice():
    filename = os.path.join(OUTPUT_DIR, "GST_Notice_DRC-01_June2024.pdf")
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("OFFICE OF THE COMMISSIONER OF GST", title_style))
    story.append(Paragraph("DELHI ZONE - WEST COMMISSIONERATE", title_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("FORM GST DRC-01", heading_style))
    story.append(Paragraph("Reference No: ZA070624000789B", body_style))
    story.append(Paragraph("Date of Issue: 15-Jun-2024", body_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("To,", body_style))
    story.append(Paragraph(f"<b>{CLIENT_NAME}</b>", body_style))
    story.append(Paragraph(f"GSTIN: {CLIENT_GSTIN}", body_style))
    story.append(Paragraph(CLIENT_ADDRESS, body_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Subject:</b> Show Cause Notice under Section 73 of CGST Act, 2017 - Mismatch in GSTR-2A and GSTR-3B for FY 2023-24", body_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Whereas, on examination of records and returns filed by you for the financial year 2023-24, "
        "it has been observed that there exists a mismatch between the Input Tax Credit (ITC) claimed "
        "in your GSTR-3B returns and the auto-populated GSTR-2A statement reflecting supplies received from registered suppliers.",
        body_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Particulars of Mismatch:</b>", body_style))
    mismatch = [
        ["Particulars", "Amount (Rs.)"],
        ["ITC claimed in GSTR-3B (FY 2023-24)", "14,82,540.00"],
        ["ITC reflected in GSTR-2A (FY 2023-24)", "12,15,820.00"],
        ["Excess ITC claimed (Disputed)", "2,66,720.00"],
        ["Interest @ 18% p.a. (estimated)", "32,006.40"],
        ["Penalty u/s 73(9) (10% of tax)", "26,672.00"],
        ["Total Demand", "3,25,398.40"],
    ]
    t = Table(mismatch, colWidths=[10*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "You are hereby required to show cause within 30 days from the date of receipt of this notice "
        "as to why the aforementioned amount along with applicable interest and penalty should not be "
        "recovered from you under the provisions of Section 73 of the CGST Act, 2017.",
        body_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "You may furnish your reply along with supporting documents in Form GST DRC-06 through the GST portal. "
        "Failure to respond within the stipulated time will result in ex-parte adjudication.",
        body_style
    ))
    story.append(Spacer(1, 18))

    story.append(Paragraph("Sd/-", body_style))
    story.append(Paragraph("(Rajesh Kumar)", body_style))
    story.append(Paragraph("Superintendent, GST Range-VII", body_style))

    doc.build(story)
    print(f"   Generated: {filename}")


# ------- DOC 3: Sales Ledger Extract -------
def generate_sales_ledger():
    filename = os.path.join(OUTPUT_DIR, "Sales_Ledger_Q1_FY2024-25.pdf")
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            leftMargin=1.5*cm, rightMargin=1.5*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph(CLIENT_NAME, title_style))
    story.append(Paragraph("Sales Ledger Extract - Quarter 1, FY 2024-25", body_style))
    story.append(Paragraph(f"GSTIN: {CLIENT_GSTIN} | PAN: {CLIENT_PAN}", body_style))
    story.append(Spacer(1, 12))

    rows = [["Date", "Invoice No.", "Customer", "Taxable Value", "CGST", "SGST", "IGST", "Total"]]
    customers = ["Bharat Industries", "Singh Enterprises", "Modern Traders",
                 "Kapoor & Sons", "Vikram Sales Corp", "Mahalaxmi Trading"]
    
    random.seed(42)
    total_taxable = total_cgst = total_sgst = total_igst = total_amount = 0
    
    for i in range(15):
        date = datetime(2024, 4, 1) + timedelta(days=random.randint(0, 90))
        inv_no = f"AT/24-25/{1001+i:04d}"
        customer = random.choice(customers)
        taxable = round(random.uniform(25000, 250000), 2)
        is_interstate = random.random() < 0.3
        
        if is_interstate:
            cgst = sgst = 0
            igst = round(taxable * 0.18, 2)
        else:
            cgst = sgst = round(taxable * 0.09, 2)
            igst = 0
        
        total = taxable + cgst + sgst + igst
        rows.append([
            date.strftime("%d-%m-%Y"), inv_no, customer,
            f"{taxable:,.2f}", f"{cgst:,.2f}", f"{sgst:,.2f}",
            f"{igst:,.2f}", f"{total:,.2f}"
        ])
        total_taxable += taxable
        total_cgst += cgst
        total_sgst += sgst
        total_igst += igst
        total_amount += total
    
    rows.append([
        "", "", "TOTAL",
        f"{total_taxable:,.2f}", f"{total_cgst:,.2f}", f"{total_sgst:,.2f}",
        f"{total_igst:,.2f}", f"{total_amount:,.2f}"
    ])
    
    t = Table(rows, colWidths=[2*cm, 2.5*cm, 3.5*cm, 2.3*cm, 1.7*cm, 1.7*cm, 1.7*cm, 2.3*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('ALIGN', (3,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)

    doc.build(story)
    print(f"   Generated: {filename}")


# ------- MAIN -------
if __name__ == "__main__":
    print(f"Generating documents for: {CLIENT_NAME}")
    print(f"Output folder: {OUTPUT_DIR}\n")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("[1/3] GSTR-3B Return...")
    generate_gstr3b()
    
    print("[2/3] GST Show Cause Notice...")
    generate_gst_notice()
    
    print("[3/3] Sales Ledger Extract...")
    generate_sales_ledger()
    
    print("\nDone. Generated 3 documents.")
    print(f"Open them in: {OUTPUT_DIR}")