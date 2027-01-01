"""Web dashboard. Run: streamlit run app.py"""
from io import BytesIO
import pandas as pd
import streamlit as st
from checks import check_invoices
from data import make_invoices
from database import vendor_summary

st.set_page_config(page_title="Invoice Checker", layout="wide")
st.title("Invoice Checker Dashboard")

file = st.sidebar.file_uploader("Upload invoice CSV (optional)", type="csv")
limit = st.sidebar.number_input("High amount limit (₹)", 1000, 1000000, 100000, 5000)

raw = pd.read_csv(file) if file else make_invoices()
needed = {"invoice_no", "vendor", "invoice_date", "amount", "po_number"}
if not needed <= set(raw.columns):
    st.error(f"CSV needs these columns: {', '.join(sorted(needed))}")
    st.stop()

data = check_invoices(raw, limit)
risky = data[data["status"] == "Review"]
summary = vendor_summary(data)

a, b, c = st.columns(3)
a.metric("Total invoices", len(data))
b.metric("Need review", len(risky))
c.metric("Amount at risk", f"₹{risky['amount'].sum():,.0f}")

st.subheader("Amount at risk by vendor")
st.bar_chart(summary.set_index("vendor")["amount_at_risk"])
st.dataframe(summary, hide_index=True)

st.subheader("Invoices to review")
st.dataframe(risky, hide_index=True)

buffer = BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Summary", index=False)
    risky.to_excel(writer, sheet_name="Review", index=False)
st.download_button("Download Excel report", buffer.getvalue(), "invoice_report.xlsx")
