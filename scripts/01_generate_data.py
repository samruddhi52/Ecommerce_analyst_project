"""
01_generate_data.py
Generates a synthetic e-commerce transactions dataset that mirrors the structure
and messiness of the real UCI "Online Retail II" dataset, so every downstream
step (SQL, cleaning, EDA, RFM) is genuinely runnable end-to-end.

If you have the real dataset (UCI "Online Retail II" or the Kaggle "E-Commerce
Data" set), just replace data/online_retail_raw.csv with it -- same column
names, everything downstream still works unchanged.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# ---- Reference data -------------------------------------------------------
categories = {
    "Home Decor":      ["Ceramic Vase", "Wall Clock", "Photo Frame", "Candle Holder", "Throw Blanket"],
    "Kitchenware":      ["Enamel Mug", "Bamboo Cutting Board", "Tea Towel Set", "Spice Rack", "Cast Iron Pan"],
    "Stationery":       ["Notebook A5", "Fountain Pen", "Desk Organizer", "Sticky Note Set", "Washi Tape"],
    "Toys & Games":     ["Wooden Puzzle", "Board Game Classic", "Building Blocks", "Plush Bear", "Card Game"],
    "Garden":           ["Plant Pot Set", "Garden Gloves", "Watering Can", "Wind Chime", "Bird Feeder"],
    "Lighting":         ["String Lights", "Table Lamp", "Lantern", "Fairy Light Jar", "Wall Sconce"],
    "Bags & Travel":    ["Canvas Tote Bag", "Travel Pouch", "Weekend Duffel", "Passport Holder", "Packing Cubes"],
    "Seasonal & Gifts": ["Gift Wrap Set", "Advent Calendar", "Greeting Card Pack", "Ornament Set", "Gift Tag Bundle"],
}
products = []
stock_code = 10000
for cat, items in categories.items():
    for item in items:
        products.append((stock_code, item, cat, round(rng.uniform(2.5, 45.0), 2)))
        stock_code += 1
products_df = pd.DataFrame(products, columns=["StockCode", "Description", "Category", "BaseUnitPrice"])

countries = ["United Kingdom"] * 60 + ["Germany"] * 10 + ["France"] * 10 + ["Ireland"] * 6 + \
            ["Netherlands"] * 5 + ["Spain"] * 4 + ["Australia"] * 3 + ["Portugal"] * 2

n_customers = 2200
customer_ids = np.arange(12000, 12000 + n_customers)

# Give customers different "loyalty" profiles, weighted so most customers buy
# once or twice and a small core buys often -- a realistic right-skewed
# purchase-frequency distribution, which is what makes RFM segmentation
# meaningful later (a dataset where everyone is a repeat buyer has no
# "one-time" or "at risk" segment to find).
customer_profile = rng.choice(["low", "medium", "high"], size=len(customer_ids), p=[0.65, 0.25, 0.10])
profile_weight = {"low": 1.0, "medium": 6.0, "high": 25.0}
customer_weights = np.array([profile_weight[p] for p in customer_profile])
customer_weights = customer_weights / customer_weights.sum()

# ---- Simulate one year of daily order volume with weekday + holiday seasonality ----
date_range = pd.date_range("2023-12-01", "2024-11-30", freq="D")
rows = []
invoice_counter = 536365

for date in date_range:
    weekday_factor = 1.3 if date.weekday() < 5 else 0.7
    holiday_factor = 2.2 if date.month in (11, 12) else 1.0
    n_orders_today = int(rng.poisson(14 * weekday_factor * holiday_factor))

    for _ in range(n_orders_today):
        is_guest = rng.random() < 0.06                     # ~6% missing CustomerID
        if is_guest:
            cust_id = np.nan
            profile = "low"
        else:
            idx = rng.choice(len(customer_ids), p=customer_weights)
            cust_id = customer_ids[idx]
            profile = customer_profile[idx]

        # loyal/high-value customers order more items per basket
        basket_size = rng.integers(1, 4) if profile == "low" else rng.integers(2, 9)
        country = rng.choice(countries)
        is_cancelled = rng.random() < 0.025                 # ~2.5% cancelled orders
        invoice_no = f"C{invoice_counter}" if is_cancelled else str(invoice_counter)
        invoice_date = date + pd.Timedelta(hours=int(rng.integers(8, 20)), minutes=int(rng.integers(0, 59)))

        chosen = products_df.sample(basket_size, replace=True, random_state=rng.integers(0, 1_000_000))
        for _, prod in chosen.iterrows():
            qty = int(rng.integers(1, 6))
            if is_cancelled:
                qty = -qty
            price = round(prod["BaseUnitPrice"] * rng.uniform(0.9, 1.15), 2)

            # sprinkle in a few realistic data-entry errors
            if rng.random() < 0.004:
                qty = 0                       # zero-quantity glitch row
            if rng.random() < 0.003:
                price = -abs(price)           # bad price entry

            c = country
            if rng.random() < 0.05:
                c = c.upper() if rng.random() < 0.5 else f" {c.lower()} "   # messy casing/whitespace

            rows.append([
                invoice_no, prod["StockCode"], prod["Description"], prod["Category"],
                qty, invoice_date, price,
                (int(cust_id) if not pd.isna(cust_id) else np.nan), c
            ])
        invoice_counter += 1

df = pd.DataFrame(rows, columns=[
    "InvoiceNo", "StockCode", "Description", "Category",
    "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"
])

# duplicate ~1% of rows to mimic double-scanned line items
dupes = df.sample(frac=0.01, random_state=1)
df = pd.concat([df, dupes], ignore_index=True).sample(frac=1, random_state=1).reset_index(drop=True)

df.to_csv("/home/claude/ecommerce_project/data/online_retail_raw.csv", index=False)
print(f"Generated {len(df):,} line items across {df['InvoiceNo'].nunique():,} invoices "
      f"and {df['CustomerID'].nunique():,} known customers.")
print(df.head(3).to_string())
