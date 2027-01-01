"""Web dashboard. Run: streamlit run app.py"""
from io import BytesIO
import pandas as pd
import streamlit as st
from checks import check_invoices
from data import make_invoices
from ai_explain import explain
from risk_model import add_risk_score
from database import run_queries
from pdf_reader import read_invoice

st.set_page_config(page_title="Invoice Checker", layout="wide")
st.title("Invoice Checker Dashboard")

file = st.sidebar.file_uploader("Upload invoice CSV (optional)", type="csv")
limit = st.sidebar.number_input("High amount limit (₹)", 1000, 1000000, 100000, 5000)

pdfs = st.sidebar.file_uploader("Add invoice PDFs", type="pdf", accept_multiple_files=True)

raw = pd.read_csv(file) if file else make_invoices()
needed = {"invoice_no", "vendor", "invoice_date", "amount", "po_number"}
if not needed <= set(raw.columns):
    st.error(f"CSV needs these columns: {', '.join(sorted(needed))}")
    st.stop()

new_rows = []
for pdf in pdfs:
    try:
        new_rows.append(read_invoice(pdf))
    except Exception as error:
        st.sidebar.error(f"{pdf.name}: {error}")
if new_rows:
    raw = pd.concat([raw, pd.DataFrame(new_rows)], ignore_index=True)

data = add_risk_score(check_invoices(raw, limit))
risky = data[data["status"] == "Review"].sort_values("risk_score", ascending=False)
results = run_queries(data)
summary = results["Vendor ranking"]

a, b, c = st.columns(3)
a.metric("Total invoices", len(data))
b.metric("Need review", len(risky))
c.metric("Amount at risk", f"₹{risky['amount'].sum():,.0f}")

overview, analysis, review = st.tabs(["Charts", "SQL analysis", "Review list"])

with overview:
    left, right = st.columns(2)
    left.subheader("Amount at risk by vendor")
    left.bar_chart(summary.set_index("vendor")["amount_at_risk"])
    right.subheader("Issues by type")
    right.bar_chart(risky["issues"].str.split("; ").explode().value_counts())
    trend = results["Monthly trend"].set_index("month")
    left.subheader("Monthly spend")
    left.line_chart(trend["total"])
    right.subheader("Running total")
    right.area_chart(trend["running_total"])
    st.subheader("Every invoice by date and amount")
    st.scatter_chart(data, x="invoice_date", y="amount", color="status")

with analysis:
    for name, table in results.items():
        st.subheader(name)
        st.dataframe(table, hide_index=True)

with review:
    if new_rows:
        st.subheader("Uploaded PDF results")
        st.dataframe(data.tail(len(new_rows)), hide_index=True)
    st.subheader("Invoices to review (highest risk first)")
    st.dataframe(risky, hide_index=True)
    st.subheader("Explain an invoice")
    chosen = st.selectbox("Invoice", data.sort_values("risk_score", ascending=False)["invoice_no"])
    if st.button("Explain"):
        st.info(explain(data[data["invoice_no"] == chosen].iloc[0]))

buffer = BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Summary", index=False)
    risky.to_excel(writer, sheet_name="Review", index=False)
st.download_button("Download Excel report", buffer.getvalue(), "invoice_report.xlsx")
