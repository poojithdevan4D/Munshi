import pypdf

pdf_path = r"C:\Munshi\data\sharma_associates\acme_trading\GSTR-3B_April_2024.pdf"

reader = pypdf.PdfReader(pdf_path)
print(f"Pages: {len(reader.pages)}")
print(f"\n--- First Page Text ---")
print(reader.pages[0].extract_text())