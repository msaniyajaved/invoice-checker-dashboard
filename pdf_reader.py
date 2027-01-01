"""Read one invoice from a text PDF (not a scanned image)."""
import re
import pdfplumber

PATTERNS = {
    "invoice_no": r"Invoice No:[ \t]*(\S+)",
    "vendor": r"Vendor:[ \t]*(.+)",
    "invoice_date": r"Date:[ \t]*(\d{4}-\d{2}-\d{2})",
    "amount": r"Amount:[ \t]*(?:Rs\.?)?[ \t]*([\d,]+(?:\.\d+)?)",
    "po_number": r"PO Number:[ \t]*(\S*)",
}

def parse_text(text):
    row = {}
    for field, pattern in PATTERNS.items():
        found = re.search(pattern, text)
        row[field] = found.group(1).strip() if found else ""
    if not (row["vendor"] and row["invoice_date"] and row["amount"]):
        raise ValueError("Could not find vendor, date or amount")
    row["amount"] = float(row["amount"].replace(",", ""))
    return row

def read_invoice(file):
    with pdfplumber.open(file) as pdf:
        return parse_text("\n".join(page.extract_text() or "" for page in pdf.pages))
