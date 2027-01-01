import pandas as pd
from checks import check_invoices

def test_finds_problems():
    df = pd.DataFrame({"vendor": ["A", "A", "B"], "invoice_date": ["d", "d", "d"],
                       "amount": [10, 10, 500], "po_number": ["P1", "P2", ""]})
    out = check_invoices(df, limit=100)
    assert list(out["issues"]) == ["Duplicate", "Duplicate", "Missing PO; High amount"]
