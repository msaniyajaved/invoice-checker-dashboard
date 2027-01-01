"""Made-up invoice data, with some mistakes added on purpose."""
import random
from datetime import date, timedelta
import pandas as pd

def make_invoices(n=300, seed=7):
    r = random.Random(seed)
    rows = []
    for i in range(1, n + 1):
        rows.append({
            "invoice_no": f"INV{i:04}",
            "vendor": r.choice(["Asha Traders", "Blue Tech", "City Supplies", "Delta Services"]),
            "invoice_date": str(date(2026, 10, 1) + timedelta(days=r.randint(0, 90))),
            "amount": r.randint(1000, 90000),
            "po_number": "" if r.random() < 0.06 else f"PO{r.randint(1000, 9999)}",
        })
    for row in r.sample(rows, 12):          # very high amounts
        row["amount"] *= 6
    for row in r.sample(rows, 10):          # same bill sent twice
        rows.append({**row, "invoice_no": row["invoice_no"] + "-A"})
    return pd.DataFrame(rows)
