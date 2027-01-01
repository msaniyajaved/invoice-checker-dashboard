"""Save results in SQLite and summarise them with SQL."""
import sqlite3
import pandas as pd

def vendor_summary(df):
    con = sqlite3.connect(":memory:")
    df.to_sql("invoices", con, index=False)
    query = """
        SELECT vendor,
               COUNT(*) AS invoices,
               SUM(status = 'Review') AS to_review,
               SUM(CASE WHEN status = 'Review' THEN amount ELSE 0 END) AS amount_at_risk
        FROM invoices
        GROUP BY vendor
        ORDER BY amount_at_risk DESC
    """
    result = pd.read_sql(query, con)
    con.close()
    return result
