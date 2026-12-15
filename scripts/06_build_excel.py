import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter

ARIAL = Font(name="Arial", size=10)
HEADER_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="2E5266")
TITLE_FONT = Font(name="Arial", size=13, bold=True)

clean = pd.read_csv("/home/claude/ecommerce_project/data/online_retail_clean.csv", parse_dates=["InvoiceDate"])
clean["Month"] = clean["InvoiceDate"].dt.to_period("M").astype(str)
clean = clean[["InvoiceNo", "StockCode", "Description", "Category", "Quantity",
               "InvoiceDate", "UnitPrice", "CustomerID", "Country", "CustomerType", "Revenue", "Month"]]

order_summary = clean.groupby("InvoiceNo", as_index=False).agg(
    Month=("Month", "first"), Country=("Country", "first"),
    CustomerID=("CustomerID", "first"), CustomerType=("CustomerType", "first"),
    OrderRevenue=("Revenue", "sum"),
)

rfm = pd.read_csv("/home/claude/ecommerce_project/data/rfm_segments.csv")

wb = Workbook()

def write_df(ws, df, start_row=1):
    for j, col in enumerate(df.columns, start=1):
        c = ws.cell(row=start_row, column=j, value=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
    for i, row in enumerate(df.itertuples(index=False), start=start_row + 1):
        for j, val in enumerate(row, start=1):
            cell = ws.cell(row=i, column=j, value=(str(val) if pd.isna(val) is False and hasattr(val, "strftime") else (None if pd.isna(val) else val)))
            cell.font = ARIAL
    for j, col in enumerate(df.columns, start=1):
        ws.column_dimensions[get_column_letter(j)].width = max(12, len(col) + 2)
    return start_row + len(df)  # last data row index

# ---- Sheet 1: Cleaned Data --------------------------------------------
ws1 = wb.active
ws1.title = "Cleaned Data"
clean_out = clean.copy()
clean_out["InvoiceDate"] = clean_out["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M")
last_clean_row = write_df(ws1, clean_out)
ws1.freeze_panes = "A2"

# ---- Sheet 2: Order Summary ---------------------------------------------
ws2 = wb.create_sheet("Order Summary")
last_order_row = write_df(ws2, order_summary)
ws2.freeze_panes = "A2"

# ---- Sheet 3: RFM Segments ------------------------------------------------
ws3 = wb.create_sheet("RFM Segments")
last_rfm_row = write_df(ws3, rfm)
ws3.freeze_panes = "A2"

# ---- Sheet 4: Pivot Summary (formulas only) -------------------------------
ws4 = wb.create_sheet("Pivot Summary")
ws4.sheet_view.showGridLines = False
for col, w in zip("ABCDE", [26, 16, 16, 16, 60]):
    ws4.column_dimensions[col].width = w

r = 1
ws4.cell(row=r, column=1, value="Retail Sales & Customer Analysis \u2014 Pivot Summary").font = TITLE_FONT
r += 2

ws4.cell(row=r, column=1, value="KEY METRICS").font = Font(name="Arial", bold=True, size=11)
r += 1
kpi_rows = [
    ("Total Revenue", f"=SUM('Cleaned Data'!K2:K{last_clean_row})"),
    ("Total Line Items", f"=COUNTA('Cleaned Data'!A2:A{last_clean_row})"),
    ("Distinct Orders", f"=COUNTA('Order Summary'!A2:A{last_order_row})"),
    ("Average Order Value", f"=AVERAGE('Order Summary'!F2:F{last_order_row})"),
    ("Registered Customers", f"=COUNTA('RFM Segments'!A2:A{last_rfm_row})"),
    ("Repeat Customers (2+ orders)", f"=COUNTIF('RFM Segments'!C2:C{last_rfm_row},\">=2\")"),
]
kpi_start = r
for label, formula in kpi_rows:
    ws4.cell(row=r, column=1, value=label).font = ARIAL
    c = ws4.cell(row=r, column=2, value=formula)
    c.font = ARIAL
    c.number_format = "$#,##0.00" if "Revenue" in label or "Value" in label else "#,##0"
    r += 1
ws4.cell(row=r, column=1, value="Repeat Purchase Rate").font = ARIAL
rc = ws4.cell(row=r, column=2, value=f"=B{kpi_start+5}/B{kpi_start+4}")
rc.font = ARIAL
rc.number_format = "0.0%"
r += 1
ws4.cell(row=r, column=1, value="Cancellation Rate (of all invoices)").font = ARIAL
cr = ws4.cell(row=r, column=2, value=0.0305)   # sourced hardcoded value -- see note
cr.font = ARIAL
cr.number_format = "0.0%"
ws4.cell(row=r, column=3, value="Source: sql/queries.sql, Q7 (run against orders_raw before cleaning removed cancellations)").font = Font(name="Arial", size=8, italic=True)
r += 2

def build_lookup_table(ws, start_row, title, categories, lookup_range_sheet, lookup_col, value_col, rowcount):
    ws.cell(row=start_row, column=1, value=title).font = Font(name="Arial", bold=True, size=11)
    start_row += 1
    ws.cell(row=start_row, column=1, value="Category").font = HEADER_FONT
    ws.cell(row=start_row, column=1).fill = HEADER_FILL
    ws.cell(row=start_row, column=2, value="Revenue").font = HEADER_FONT
    ws.cell(row=start_row, column=2).fill = HEADER_FILL
    start_row += 1
    first = start_row
    for cat in categories:
        ws.cell(row=start_row, column=1, value=cat).font = ARIAL
        formula = (f"=SUMIF('{lookup_range_sheet}'!${lookup_col}$2:${lookup_col}${rowcount},A{start_row},"
                   f"'{lookup_range_sheet}'!${value_col}$2:${value_col}${rowcount})")
        c = ws.cell(row=start_row, column=2, value=formula)
        c.font = ARIAL
        c.number_format = "$#,##0.00"
        start_row += 1
    return start_row + 1

categories = sorted(clean["Category"].unique().tolist())
months = sorted(clean["Month"].unique().tolist())
countries = sorted(clean["Country"].unique().tolist())
segments = rfm["Segment"].unique().tolist()

r = build_lookup_table(ws4, r, "REVENUE BY CATEGORY", categories, "Cleaned Data", "D", "K", last_clean_row)
r = build_lookup_table(ws4, r, "REVENUE BY MONTH", months, "Cleaned Data", "L", "K", last_clean_row)
r = build_lookup_table(ws4, r, "REVENUE BY COUNTRY", countries, "Cleaned Data", "I", "K", last_clean_row)

# Segment table needs both customer count and revenue -> custom block
ws4.cell(row=r, column=1, value="CUSTOMERS & REVENUE BY RFM SEGMENT").font = Font(name="Arial", bold=True, size=11)
r += 1
for j, h in enumerate(["Segment", "Customers", "Revenue"], start=1):
    ws4.cell(row=r, column=j, value=h).font = HEADER_FONT
    ws4.cell(row=r, column=j).fill = HEADER_FILL
r += 1
for seg in segments:
    ws4.cell(row=r, column=1, value=seg).font = ARIAL
    c1 = ws4.cell(row=r, column=2, value=f"=COUNTIF('RFM Segments'!$I$2:$I${last_rfm_row},A{r})")
    c1.font = ARIAL
    c2 = ws4.cell(row=r, column=3, value=f"=SUMIF('RFM Segments'!$I$2:$I${last_rfm_row},A{r},'RFM Segments'!$D$2:$D${last_rfm_row})")
    c2.font = ARIAL
    c2.number_format = "$#,##0.00"
    r += 1

wb.save("/home/claude/ecommerce_project/dashboard/retail_analysis.xlsx")
print(f"Rows -> Cleaned Data: {last_clean_row-1}, Order Summary: {last_order_row-1}, RFM Segments: {last_rfm_row-1}")
print("Categories:", categories)
print("Months:", months)
print("Countries:", countries)
print("Segments:", segments)
