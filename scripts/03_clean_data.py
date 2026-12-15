"""
03_clean_data.py
Cleans the raw dataset and prints a log of exactly what was removed and why --
this log is the kind of thing you should be ready to explain in an interview.
"""
import pandas as pd

df = pd.read_csv("/home/claude/ecommerce_project/data/online_retail_raw.csv", parse_dates=["InvoiceDate"])
log = [f"Raw rows: {len(df):,}"]

# 1. Standardize country names (strip whitespace, title case)
df["Country"] = df["Country"].str.strip().str.title()

# 2. Remove cancelled orders (InvoiceNo starting with 'C') -- these represent
#    returns/cancellations, not completed sales, and would inflate/deflate
#    revenue if left mixed in with normal orders.
before = len(df)
df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
log.append(f"Removed {before - len(df):,} cancelled-order line items")

# 3. Remove data-entry errors: non-positive quantity or price
before = len(df)
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
log.append(f"Removed {before - len(df):,} rows with zero/negative quantity or price")

# 4. Remove exact duplicate rows (double-scanned line items)
before = len(df)
df = df.drop_duplicates()
log.append(f"Removed {before - len(df):,} exact duplicate rows")

# 5. Flag (don't drop) missing CustomerID as guest checkouts -- these are
#    still valid revenue, just not attributable to a known customer, so they
#    stay in the revenue/product analysis but are excluded from anything
#    customer-level (repeat rate, RFM).
df["CustomerType"] = df["CustomerID"].apply(lambda x: "Guest" if pd.isna(x) else "Registered")
log.append(f"Flagged {int((df['CustomerType']=='Guest').sum()):,} guest-checkout rows (kept, excluded from customer-level analysis)")

# 6. Add a computed revenue column used everywhere downstream
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

log.append(f"Final clean rows: {len(df):,}")

df.to_csv("/home/claude/ecommerce_project/data/online_retail_clean.csv", index=False)

print("\n".join(log))
