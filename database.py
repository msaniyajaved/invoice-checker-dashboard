"""SQL analysis using SQLite: GROUP BY, CTEs and window functions."""
import sqlite3
import pandas as pd

QUERIES = {
    "Vendor ranking": """
        SELECT vendor, COUNT(*) AS invoices, SUM(status='Review') AS to_review,
               SUM(CASE WHEN status='Review' THEN amount ELSE 0 END) AS amount_at_risk,
               RANK() OVER (ORDER BY SUM(CASE WHEN status='Review' THEN amount ELSE 0 END) DESC) AS risk_rank
        FROM invoices GROUP BY vendor ORDER BY risk_rank""",
    "Monthly trend": """
        WITH monthly AS (
            SELECT substr(invoice_date,1,7) AS month, SUM(amount) AS total
            FROM invoices GROUP BY month)
        SELECT month, total,
               SUM(total) OVER (ORDER BY month) AS running_total,
               total - LAG(total) OVER (ORDER BY month) AS change
        FROM monthly ORDER BY month""",
    "Top 3 bills per vendor": """
        WITH ranked AS (
            SELECT vendor, invoice_no, amount,
                   ROW_NUMBER() OVER (PARTITION BY vendor ORDER BY amount DESC) AS position
            FROM invoices)
        SELECT * FROM ranked WHERE position <= 3""",
    "Above vendor average": """
        WITH average AS (
            SELECT vendor, AVG(amount) AS vendor_avg FROM invoices GROUP BY vendor)
        SELECT i.invoice_no, i.vendor, i.amount, ROUND(a.vendor_avg) AS vendor_avg,
               ROUND(i.amount / a.vendor_avg, 1) AS times_average
        FROM invoices i JOIN average a ON i.vendor = a.vendor
        WHERE i.amount > 2 * a.vendor_avg ORDER BY times_average DESC""",
}

def run_queries(df):
    con = sqlite3.connect(":memory:")
    df.to_sql("invoices", con, index=False)
    results = {name: pd.read_sql(q, con) for name, q in QUERIES.items()}
    con.close()
    return results
