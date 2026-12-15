# Retail Sales & Customer Analysis (Data Analyst Portfolio Project)

End-to-end analysis of e-commerce transaction data: SQL querying, data cleaning,
exploratory analysis, RFM customer segmentation, an Excel pivot workbook, and an
interactive dashboard.

## Why this project

Built to demonstrate the core skill set expected of a data analyst intern: SQL,
data cleaning, Python/pandas analysis, statistical segmentation, spreadsheet work,
dashboarding, and — most importantly — turning numbers into a business
recommendation a stakeholder would actually act on.

## About the dataset

This project uses a **synthetic dataset** generated in `scripts/01_generate_data.py`
that mirrors the exact structure and real-world messiness (cancellations, missing
customer IDs, duplicate rows, inconsistent country casing) of the well-known
UCI **"Online Retail II"** dataset. It was generated this way so every step below
is genuinely runnable, with no external download required.

**To use the real dataset instead:** download "Online Retail II" from the UCI
Machine Learning Repository or Kaggle, rename its columns to match
(`InvoiceNo, StockCode, Description, Category, Quantity, InvoiceDate, UnitPrice,
CustomerID, Country`), save it as `data/online_retail_raw.csv`, and skip straight
to step 2 — nothing else changes.

## Project structure

```
ecommerce_project/
├── data/
│   ├── online_retail_raw.csv       # raw synthetic transactions (messy, as-is)
│   ├── online_retail_clean.csv     # after cleaning (step 3)
│   ├── rfm_segments.csv            # per-customer RFM scores + segment
│   └── retail.db                   # SQLite database used for SQL querying
├── sql/
│   └── queries.sql                 # the 7 core business-question queries
├── scripts/
│   ├── 01_generate_data.py         # synthetic data generator
│   ├── 02_load_to_sql.py           # loads raw CSV into SQLite
│   ├── 03_clean_data.py            # cleaning steps + printed audit log
│   ├── 04_eda.py                   # exploratory charts
│   ├── 05_rfm_segmentation.py      # RFM scoring + segmentation
│   ├── 06_build_excel.py           # builds the Excel pivot workbook
│   └── 07_build_dashboard.py       # builds the interactive HTML dashboard
├── charts/                         # PNG charts from the EDA step
├── dashboard/
│   ├── retail_analysis.xlsx        # cleaned data + live-formula pivot summary
│   ├── dashboard_data.json         # aggregates powering the dashboard
│   └── dashboard.html              # interactive dashboard (open in any browser)
├── insights_summary.md             # one-page executive summary + recommendations
└── README.md
```

## How to reproduce

```bash
pip install pandas numpy matplotlib seaborn openpyxl
python scripts/01_generate_data.py
python scripts/02_load_to_sql.py
python scripts/03_clean_data.py
python scripts/04_eda.py
python scripts/05_rfm_segmentation.py
python scripts/06_build_excel.py     # then open in Excel; formulas are live
python scripts/07_build_dashboard.py # then open dashboard.html in a browser
```

## What each skill is demonstrated where

| Skill | Where |
|---|---|
| SQL (GROUP BY, JOIN-ready schema, CTEs, window-style aggregation) | `sql/queries.sql` |
| Data cleaning & documentation | `scripts/03_clean_data.py` |
| Exploratory data analysis / visualization | `scripts/04_eda.py`, `charts/` |
| Statistical customer segmentation (RFM) | `scripts/05_rfm_segmentation.py` |
| Spreadsheet modeling with live formulas | `dashboard/retail_analysis.xlsx` |
| Dashboarding | `dashboard/dashboard.html` |
| Business storytelling | `insights_summary.md` |

## Swapping in a different domain

The pipeline is generic enough to point at any transaction-level dataset with a
customer ID, a date, and a monetary amount — HR attrition, marketing campaign
performance, or SaaS subscription data would all fit the same seven scripts with
minor column renames.
