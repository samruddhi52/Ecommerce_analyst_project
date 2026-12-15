"""
02_load_to_sql.py
Loads the raw CSV into a SQLite database so we can query it with real SQL,
the same way you would against a company's transactional database.
"""
import sqlite3
import pandas as pd

df = pd.read_csv("/home/claude/ecommerce_project/data/online_retail_raw.csv", parse_dates=["InvoiceDate"])

conn = sqlite3.connect("/home/claude/ecommerce_project/data/retail.db")
df.to_sql("orders_raw", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX IF NOT EXISTS idx_customer ON orders_raw(CustomerID)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_invoice ON orders_raw(InvoiceNo)")
conn.commit()

print(f"Loaded {len(df):,} rows into orders_raw @ retail.db")
conn.close()
