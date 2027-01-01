# Invoice Checker Dashboard

A web app that finds risky invoices before payment. All data is made up.

## Features
- Finds duplicate invoices, missing PO numbers and very high amounts
- SQL analysis with CTEs and window functions
- Reads invoices from text PDFs
- Risk score using Isolation Forest plus rules
- Optional Gen AI explanation (needs an API key)
- Dashboard with chart, CSV upload and Excel download
- Automated test

## Tech
Python, pandas, Streamlit, SQL, openpyxl, pytest

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Test
    pytest
