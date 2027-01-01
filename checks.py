"""Rules that find risky invoices."""
import pandas as pd

def check_invoices(df, limit=100000):
    df = df.copy()
    po = df["po_number"].fillna("").astype(str).str.strip()
    rules = {
        "Duplicate": df.duplicated(["vendor", "invoice_date", "amount"], keep=False),
        "Missing PO": po == "",
        "High amount": df["amount"] > limit,
    }
    df["issues"] = ""
    for name, mask in rules.items():
        df.loc[mask, "issues"] += name + "; "
    df["issues"] = df["issues"].str.rstrip("; ")
    df["status"] = "OK"
    df.loc[df["issues"] != "", "status"] = "Review"
    return df
