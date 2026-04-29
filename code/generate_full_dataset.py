"""
Munshi - Full Synthetic Dataset Generator
Generates documents across 5 fake CA firm clients.
Mix of typed PDFs (most) and scanned-style PDFs (some).
"""

import os
import io
import random
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

random.seed(42)
BASE_DIR = r"C:\Munshi\data\sharma_associates"

styles = getSampleStyleSheet()
title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=14, alignment=TA_CENTER, spaceAfter=12)
heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=11, alignment=TA_LEFT, spaceAfter=8)
body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, alignment=TA_LEFT, spaceAfter=6)


CLIENTS = {
    "patel_textiles": {
        "name": "Patel Textiles",
        "type": "Sole Proprietorship",
        "gstin": "24ABCPP1234E1Z2",
        "pan": "ABCPP1234E",
        "address": "Plot 18, GIDC Industrial Estate, Surat, Gujarat - 395003",
        "industry": "Textile Manufacturing",
        "fy_turnover": "4.85 Cr",
    },
    "mehta_clinic": {
        "name": "Dr. Rakesh Mehta - Medical Practice",
        "type": "Individual Professional",
        "gstin": None,
        "pan": "AAEPM5678F",
        "address": "204, Saket Towers, Saket, New Delhi - 110017",
        "industry": "Medical Professional Services",
        "fy_turnover": "62.40 Lakh",
    },
    "krishna_restaurant": {
        "name": "Krishna Restaurant LLP",
        "type": "Limited Liability Partnership",
        "gstin": "29AABFK7890G1Z3",
        "pan": "AABFK7890G",
        "address": "78, Brigade Road, Bangalore, Karnataka - 560025",
        "industry": "Restaurant (Composition Scheme)",
        "fy_turnover": "1.25 Cr",
    },
    "techflow_solutions": {
        "name": "TechFlow Solutions Pvt Ltd",
        "type": "Private Limited",
        "gstin": "29AABCT5612H1Z9",
        "pan": "AABCT5612H",
        "address": "12th Floor, Embassy Tech Square, Outer Ring Road, Bangalore - 560103",
        "industry": "IT Services / Software Export",
        "fy_turnover": "8.40 Cr",
    },
}

CA_FIRM = "Sharma & Associates, Chartered Accountants"
CA_FRN = "012345N"


def make_scanned_version(pdf_text_lines, output_path, title="Document"):
    img_width, img_height = 1240, 1754
    paper_color = (245 + random.randint(-5, 5), 240 + random.randint(-5, 5), 225 + random.randint(-5, 5))
    img = Image.new("RGB", (img_width, img_height), color=paper_color)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 26)
        title_font = ImageFont.truetype("arialbd.ttf", 38)
    except Exception:
        try:
            font = ImageFont.truetype("arial.ttf", 26)
            title_font = ImageFont.truetype("arial.ttf", 38)
        except Exception:
            font = ImageFont.load_default()
            title_font = font

    ink_color = (35, 30, 25)
    draw.text((100, 90), title, fill=ink_color, font=title_font)
    title_bbox = draw.textbbox((100, 90), title, font=title_font)
    draw.line([(100, title_bbox[3]+5), (title_bbox[2], title_bbox[3]+5)], fill=ink_color, width=2)

    y = 200
    for line in pdf_text_lines:
        if y > img_height - 150:
            break
        line_ink = (
            ink_color[0] + random.randint(-15, 25),
            ink_color[1] + random.randint(-15, 25),
            ink_color[2] + random.randint(-15, 25),
        )
        draw.text((100 + random.randint(-2, 2), y), line, fill=line_ink, font=font)
        y += 42

    fold_x = img_width // 2 + random.randint(-30, 30)
    for fy in range(0, img_height, 2):
        shade = random.randint(200, 220)
        draw.line([(fold_x, fy), (fold_x, fy+1)], fill=(shade, shade-5, shade-15), width=1)

    pixels = img.load()
    for px in range(img_width):
        for py in range(img_height):
            dist_edge = min(px, py, img_width-px, img_height-py)
            if dist_edge < 40:
                darken = 35 - int(dist_edge * 0.8)
                if darken < 0: darken = 0
                r, g, b = pixels[px, py]
                pixels[px, py] = (max(0, r-darken), max(0, g-darken), max(0, b-darken))

    for _ in range(4500):
        x = random.randint(0, img_width - 1)
        py = random.randint(0, img_height - 1)
        shade = random.randint(40, 140)
        pixels[x, py] = (shade, shade-5, shade-10)

    for _ in range(15):
        cx = random.randint(50, img_width - 50)
        cy = random.randint(50, img_height - 50)
        radius = random.randint(3, 8)
        for dx in range(-radius, radius):
            for dy in range(-radius, radius):
                if dx*dx + dy*dy <= radius*radius:
                    if 0 <= cx+dx < img_width and 0 <= cy+dy < img_height:
                        intensity = random.randint(80, 160)
                        pixels[cx+dx, cy+dy] = (intensity, intensity-10, intensity-20)

    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    rotation = random.uniform(-3.5, 3.5)
    img = img.rotate(rotation, fillcolor=paper_color, expand=False)
    img = ImageEnhance.Contrast(img).enhance(0.85)
    img = ImageEnhance.Brightness(img).enhance(0.95)

    img = img.convert("RGB")
    jpeg_buffer = io.BytesIO()
    img.save(jpeg_buffer, format="JPEG", quality=72)
    jpeg_buffer.seek(0)
    img_with_artifacts = Image.open(jpeg_buffer)
    img_with_artifacts.save(output_path, "PDF", resolution=150.0)
    print("   Generated (SCANNED): " + output_path)


def build_pdf(filename, story):
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    doc.build(story)
    print("   Generated (TYPED):   " + filename)


def doc_gstr3b(client, month, year, taxable_value, itc_avail, output_path):
    cgst = round(taxable_value * 0.09, 2)
    sgst = cgst
    story = []
    story.append(Paragraph("FORM GSTR-3B", title_style))
    story.append(Paragraph("Summary Return for the Tax Period: " + month + " " + str(year), body_style))
    story.append(Spacer(1, 12))

    info = [
        ["GSTIN:", client["gstin"], "Legal Name:", client["name"]],
        ["Tax Period:", month + " " + str(year), "Date of Filing:", "20-" + month[:3] + "-" + str(year)],
        ["Status:", "Filed", "ARN:", "AA" + str(random.randint(10**11, 10**12-1)) + "X"],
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

    story.append(Paragraph("3.1 Details of Outward Supplies", heading_style))
    outward = [
        ["Nature of Supplies", "Taxable Value", "IGST", "CGST", "SGST"],
        ["(a) Outward taxable supplies", "{:,.2f}".format(taxable_value), "0.00", "{:,.2f}".format(cgst), "{:,.2f}".format(sgst)],
        ["(b) Zero rated supplies", "0.00", "0.00", "0.00", "0.00"],
        ["(c) Nil rated, exempted", "0.00", "0.00", "0.00", "0.00"],
    ]
    t = Table(outward, colWidths=[6*cm, 3*cm, 2*cm, 2*cm, 2*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    story.append(Paragraph("4. Eligible ITC", heading_style))
    itc_table = [
        ["Details", "IGST", "CGST", "SGST"],
        ["(A) ITC Available", "0.00", "{:,.2f}".format(itc_avail/2), "{:,.2f}".format(itc_avail/2)],
        ["(C) Net ITC Available", "0.00", "{:,.2f}".format(itc_avail/2), "{:,.2f}".format(itc_avail/2)],
    ]
    t = Table(itc_table, colWidths=[6*cm, 3*cm, 3*cm, 3*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)
    build_pdf(output_path, story)


def doc_audit_report(client, fy, output_path):
    story = []
    story.append(Paragraph("INDEPENDENT AUDITOR'S REPORT", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("To the Members of <b>" + client['name'] + "</b>", body_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Report on the Audit of the Financial Statements</b>", heading_style))
    story.append(Paragraph(
        "We have audited the accompanying financial statements of " + client['name'] +
        " (\"the entity\"), which comprise the Balance Sheet as at March 31, " + fy.split('-')[1] +
        ", and the Statement of Profit and Loss for the year ended on that date.",
        body_style
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Opinion</b>", heading_style))
    story.append(Paragraph(
        "In our opinion and to the best of our information and according to the explanations given to us, "
        "the aforesaid financial statements give a true and fair view in conformity with the accounting principles "
        "generally accepted in India, of the state of affairs of the entity as at March 31, " + fy.split('-')[1] +
        ", and its profit/(loss) for the year ended on that date.",
        body_style
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Key Audit Findings</b>", heading_style))
    findings = [
        "Turnover for FY " + fy + ": Rs. " + client['fy_turnover'],
        "Industry classification: " + client['industry'],
        "GSTIN status: " + ("Registered (" + client['gstin'] + ")" if client['gstin'] else "Below threshold, not registered"),
        "PAN: " + client['pan'],
        "Statutory compliance: Materially compliant with applicable laws",
        "Internal controls: Adequate for entity size",
    ]
    for f in findings:
        story.append(Paragraph("- " + f, body_style))
    story.append(Spacer(1, 18))
    story.append(Paragraph("For " + CA_FIRM, body_style))
    story.append(Paragraph("Firm Registration Number: " + CA_FRN, body_style))
    story.append(Paragraph("Date: 30-Sep-" + fy.split('-')[1], body_style))
    story.append(Paragraph("Place: New Delhi", body_style))
    build_pdf(output_path, story)


def doc_partnership_deed(client, output_path):
    story = []
    story.append(Paragraph("LIMITED LIABILITY PARTNERSHIP AGREEMENT", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>This LLP Agreement</b> is made on this 12th day of April, 2022, between:", body_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("1. <b>Mr. Krishna Murthy</b>, S/o Late Sri Venkateshwara Rao, R/o 45, MG Road, Bangalore - 560001 (\"Designated Partner 1\")", body_style))
    story.append(Paragraph("2. <b>Mrs. Lakshmi Krishna</b>, W/o Mr. Krishna Murthy, R/o 45, MG Road, Bangalore - 560001 (\"Designated Partner 2\")", body_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>WHEREAS</b> the parties have decided to form a Limited Liability Partnership for the business of running a restaurant.", body_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>NOW THEREFORE</b> the parties agree as follows:", body_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>1. Name & Address:</b> The LLP shall be known as " + client['name'] + " with its registered office at " + client['address'], body_style))
    story.append(Paragraph("<b>2. PAN:</b> " + client['pan'], body_style))
    story.append(Paragraph("<b>3. GSTIN:</b> " + client['gstin'], body_style))
    story.append(Paragraph("<b>4. Capital Contribution:</b> Total capital of Rs. 25,00,000 contributed equally (50:50) by both partners.", body_style))
    story.append(Paragraph("<b>5. Profit Sharing Ratio:</b> 50:50 between the two designated partners.", body_style))
    story.append(Paragraph("<b>6. GST Registration:</b> The LLP is registered under the Composition Scheme as turnover is below Rs. 1.5 Crore threshold.", body_style))
    story.append(Spacer(1, 18))
    story.append(Paragraph("Signed by both partners in presence of witnesses.", body_style))
    build_pdf(output_path, story)


def doc_export_invoice(client, invoice_num, customer, amount_usd, output_path):
    inr_amount = amount_usd * 83.5
    story = []
    story.append(Paragraph("EXPORT INVOICE", title_style))
    story.append(Paragraph("(Under LUT - Without Payment of IGST)", body_style))
    story.append(Spacer(1, 12))

    info = [
        ["Invoice No:", invoice_num, "Date:", "15-Jul-2024"],
        ["Exporter:", client['name'], "GSTIN:", client['gstin']],
        ["Address:", client['address'], "PAN:", client['pan']],
        ["Customer:", customer, "Country:", "United States"],
        ["LUT ARN:", "AD071224000456P", "Currency:", "USD"],
    ]
    t = Table(info, colWidths=[3*cm, 6*cm, 2*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))
    story.append(Paragraph("<b>Service Details:</b>", heading_style))
    items = [
        ["Description", "Hours", "Rate (USD)", "Amount (USD)"],
        ["Software Development - Custom CRM Module", "120", "85.00", "{:,.2f}".format(120*85)],
        ["DevOps & Cloud Infrastructure Setup", "40", "95.00", "{:,.2f}".format(40*95)],
        ["Project Management & QA", "30", "75.00", "{:,.2f}".format(30*75)],
        ["", "", "Total (USD):", "{:,.2f}".format(amount_usd)],
        ["", "", "Equivalent INR @ 83.5:", "{:,.2f}".format(inr_amount)],
    ]
    t = Table(items, colWidths=[8*cm, 2*cm, 2.5*cm, 3*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Note:</b> This is a zero-rated supply under Section 16 of the IGST Act, 2017. Tax not charged as supply is made under LUT (Letter of Undertaking).", body_style))
    build_pdf(output_path, story)


def doc_itr_summary(client, fy, gross_income, output_path):
    tax = round(gross_income * 0.30, 2) if gross_income > 1000000 else round(gross_income * 0.20, 2)
    story = []
    story.append(Paragraph("INCOME TAX RETURN ACKNOWLEDGEMENT", title_style))
    story.append(Paragraph("Form ITR - Assessment Year " + fy.split('-')[1] + "-" + str(int(fy.split('-')[1])+1), body_style))
    story.append(Spacer(1, 12))
    info = [
        ["Name:", client['name']],
        ["PAN:", client['pan']],
        ["Status:", client['type']],
        ["Address:", client['address']],
        ["Filing Date:", "15-Jul-" + fy.split('-')[1]],
        ["E-filing Acknowledgement Number:", str(random.randint(10**14, 10**15-1))],
    ]
    t = Table(info, colWidths=[5*cm, 11*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
    ]))
    story.append(t)
    story.append(Spacer(1, 18))
    story.append(Paragraph("<b>Income Computation for FY " + fy + "</b>", heading_style))
    income = [
        ["Particulars", "Amount (Rs.)"],
        ["Gross Income from Business/Profession", "{:,.2f}".format(gross_income)],
        ["Less: Allowable Deductions u/s 80C", "1,50,000.00"],
        ["Less: Allowable Deductions u/s 80D", "25,000.00"],
        ["Net Taxable Income", "{:,.2f}".format(gross_income - 175000)],
        ["Tax Computed", "{:,.2f}".format(tax)],
        ["Add: Health & Education Cess @ 4%", "{:,.2f}".format(tax*0.04)],
        ["Total Tax Liability", "{:,.2f}".format(tax*1.04)],
    ]
    t = Table(income, colWidths=[10*cm, 5*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    build_pdf(output_path, story)


def doc_tds_certificate(client, output_path):
    story = []
    story.append(Paragraph("FORM NO. 16A", title_style))
    story.append(Paragraph("[Certificate under section 203 of the Income-tax Act, 1961]", body_style))
    story.append(Paragraph("for tax deducted at source on income other than salary", body_style))
    story.append(Spacer(1, 12))
    info = [
        ["Name & Address of Deductor:", client['name'] + ", " + client['address']],
        ["PAN of Deductor:", client['pan']],
        ["TAN of Deductor:", "SRTP12345A"],
        ["CIT (TDS):", "Surat"],
        ["Quarter:", "Q2 FY 2024-25 (Jul-Sep 2024)"],
    ]
    t = Table(info, colWidths=[5*cm, 11*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (0,-1), colors.lightgrey),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Summary of TDS Deducted:</b>", heading_style))
    tds = [
        ["Section", "Nature of Payment", "Amount Paid", "TDS Deducted", "Date"],
        ["194C", "Contract Payment - Cotton Supplier", "8,50,000.00", "8,500.00", "15-Aug-2024"],
        ["194I", "Rent (Warehouse)", "3,60,000.00", "36,000.00", "31-Aug-2024"],
        ["194J", "Professional Fees - CA Firm", "1,25,000.00", "12,500.00", "30-Sep-2024"],
        ["", "Total", "13,35,000.00", "57,000.00", ""],
    ]
    t = Table(tds, colWidths=[1.5*cm, 5.5*cm, 3*cm, 3*cm, 3*cm])
    t.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    build_pdf(output_path, story)


def doc_compliance_certificate(client, output_path):
    story = []
    story.append(Paragraph("ANNUAL COMPLIANCE CERTIFICATE", title_style))
    story.append(Paragraph("For " + client['name'], body_style))
    story.append(Paragraph("Financial Year 2024-25", body_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("This is to certify that " + client['name'] + " has fulfilled the following statutory compliance requirements during FY 2024-25:", body_style))
    story.append(Spacer(1, 12))
    items = [
        "GST returns filed regularly (GSTR-1 monthly and GSTR-3B monthly) where applicable",
        "Income Tax Returns filed within the due date",
        "TDS returns (Form 26Q) filed quarterly",
        "Professional Tax remitted on due dates",
        "ROC filings (where applicable) submitted timely",
        "Total turnover for FY 2024-25: Rs. " + client['fy_turnover'],
        "Industry: " + client['industry'],
    ]
    for item in items:
        story.append(Paragraph("- " + item, body_style))
    story.append(Spacer(1, 18))
    story.append(Paragraph("<b>Issued by:</b> " + CA_FIRM, body_style))
    story.append(Paragraph("FRN: " + CA_FRN, body_style))
    story.append(Paragraph("Date: 31-Mar-2025", body_style))
    build_pdf(output_path, story)


def generate_for_client(folder, client):
    out_dir = os.path.join(BASE_DIR, folder)
    os.makedirs(out_dir, exist_ok=True)
    print("\n" + "="*60)
    print("Generating documents for: " + client['name'])
    print("Folder: " + out_dir)
    print("="*60)

    doc_audit_report(client, "2024-25", os.path.join(out_dir, "Audit_Report_FY2024-25.pdf"))
    doc_compliance_certificate(client, os.path.join(out_dir, "Compliance_Certificate_FY2024-25.pdf"))

    income_map = {
        "patel_textiles": 4850000, "mehta_clinic": 6240000,
        "krishna_restaurant": 1250000, "techflow_solutions": 8400000,
    }
    doc_itr_summary(client, "2024-25", income_map.get(folder, 5000000),
                    os.path.join(out_dir, "ITR_Acknowledgement_FY2024-25.pdf"))

    if client['gstin']:
        for month, year, taxable, itc in [
            ("April", "2024", random.uniform(800000, 2500000), random.uniform(150000, 400000)),
            ("July", "2024", random.uniform(800000, 2500000), random.uniform(150000, 400000)),
        ]:
            doc_gstr3b(client, month, year, taxable, itc,
                       os.path.join(out_dir, "GSTR-3B_" + month + "_" + year + ".pdf"))

    if folder == "krishna_restaurant":
        doc_partnership_deed(client, os.path.join(out_dir, "LLP_Partnership_Deed.pdf"))
    elif folder == "techflow_solutions":
        doc_export_invoice(client, "TF/EXP/24-25/0042", "Westwood Tech Inc, San Francisco, CA, USA",
                           18450, os.path.join(out_dir, "Export_Invoice_July2024.pdf"))
    elif folder == "patel_textiles":
        doc_tds_certificate(client, os.path.join(out_dir, "Form_16A_TDS_Q2_FY2024-25.pdf"))
    elif folder == "mehta_clinic":
        scanned_lines = [
            "DR. RAKESH MEHTA - GENERAL PHYSICIAN",
            "Saket Towers, Saket, New Delhi - 110017",
            "Reg No: DMC/12345/2010    PAN: AAEPM5678F",
            "",
            "PROFESSIONAL FEE RECEIPTS - SUMMARY",
            "Period: Apr 2024 to Sep 2024 (H1 FY 2024-25)",
            "",
            "Total Patients Consulted: 1,847",
            "Total Consultation Fees: Rs. 31,42,500",
            "Average Fee per Consultation: Rs. 1,700",
            "",
            "Mode of Payment Breakdown:",
            "  - UPI / Online: Rs. 22,15,000 (70.5%)",
            "  - Cash: Rs. 6,28,500 (20.0%)",
            "  - Cheque: Rs. 2,99,000 (9.5%)",
            "",
            "GST Status: Below threshold (Rs. 20 Lakh exemption",
            "for healthcare services - NOT APPLICABLE).",
            "",
            "Income tax filing under Section 44ADA",
            "(Presumptive Taxation for Professionals).",
            "",
            "Verified and signed,",
            "Dr. Rakesh Mehta",
            "Date: 30-Sep-2024",
        ]
        make_scanned_version(scanned_lines,
                             os.path.join(out_dir, "Practice_Receipts_H1_FY2024-25_SCANNED.pdf"),
                             title="PATIENT RECEIPT SUMMARY")

    if folder == "patel_textiles":
        scanned_lines = [
            "OFFICE OF THE COMMISSIONER OF GST",
            "GUJARAT ZONE - SURAT COMMISSIONERATE",
            "",
            "FORM GST DRC-01A (Pre-Show Cause Intimation)",
            "Reference No: ZA240824000123Q",
            "Date of Issue: 22-Aug-2024",
            "",
            "To:",
            "Patel Textiles",
            "GSTIN: 24ABCPP1234E1Z2",
            "Plot 18, GIDC Industrial Estate,",
            "Surat, Gujarat - 395003",
            "",
            "Subject: Discrepancy in GSTR-1 vs E-way Bill Data",
            "for the period April 2024 - June 2024",
            "",
            "Sir/Madam,",
            "",
            "It has come to our attention that there is a",
            "mismatch of Rs. 4,82,000 between the outward",
            "supplies declared in your GSTR-1 returns and the",
            "value of goods transported as per E-way bills",
            "generated for the period mentioned above.",
            "",
            "You are requested to provide a clarification along",
            "with supporting reconciliation within 15 days.",
            "",
            "Failure to respond will result in further action",
            "under Section 73 of the CGST Act.",
            "",
            "(Sd/-) Suresh Patel",
            "Superintendent, GST Division",
        ]
        make_scanned_version(scanned_lines,
                             os.path.join(out_dir, "GST_PreNotice_Aug2024_SCANNED.pdf"),
                             title="GST DRC-01A INTIMATION")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("MUNSHI - FULL DATASET GENERATOR")
    print("Sharma & Associates, Chartered Accountants")
    print("="*60)

    for folder, client in CLIENTS.items():
        generate_for_client(folder, client)

    print("\n" + "="*60)
    print("DONE. All client folders populated.")
    print("Total clients: " + str(len(CLIENTS) + 1) + " (including Acme Trading from Day 3)")
    print("Open File Explorer: C:\\Munshi\\data\\sharma_associates\\")
    print("="*60)