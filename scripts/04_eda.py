import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
df = pd.read_csv("/home/claude/ecommerce_project/data/online_retail_clean.csv", parse_dates=["InvoiceDate"])
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
CHARTS = "/home/claude/ecommerce_project/charts"

# 1. Monthly revenue trend
monthly = df.groupby("Month")["Revenue"].sum().reset_index()
plt.figure(figsize=(9, 4.5))
plt.plot(monthly["Month"], monthly["Revenue"], marker="o", color="#2E5266", linewidth=2)
plt.xticks(rotation=45, ha="right")
plt.title("Monthly Revenue Trend")
plt.ylabel("Revenue ($)")
plt.tight_layout()
plt.savefig(f"{CHARTS}/01_monthly_revenue.png", dpi=140)
plt.close()

# 2. Top 10 products by revenue
top_products = df.groupby("Description")["Revenue"].sum().sort_values(ascending=False).head(10)
plt.figure(figsize=(9, 5))
sns.barplot(x=top_products.values, y=top_products.index, color="#6B9080")
plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue ($)")
plt.tight_layout()
plt.savefig(f"{CHARTS}/02_top_products.png", dpi=140)
plt.close()

# 3. Order value distribution
order_value = df.groupby("InvoiceNo")["Revenue"].sum()
plt.figure(figsize=(8, 4.5))
sns.histplot(order_value[order_value < order_value.quantile(0.99)], bins=40, color="#B85042")
plt.title("Distribution of Order Value (99th percentile trimmed)")
plt.xlabel("Order value ($)")
plt.tight_layout()
plt.savefig(f"{CHARTS}/03_order_value_dist.png", dpi=140)
plt.close()

# 4. Revenue by country
by_country = df.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
plt.figure(figsize=(8, 4.5))
sns.barplot(x=by_country.values, y=by_country.index, color="#4A7C9B")
plt.title("Revenue by Country")
plt.xlabel("Revenue ($)")
plt.tight_layout()
plt.savefig(f"{CHARTS}/04_revenue_by_country.png", dpi=140)
plt.close()

print("Charts saved.")
print(f"\nAOV: ${order_value.mean():,.2f}  |  Median order value: ${order_value.median():,.2f}")
print(f"Peak month: {monthly.loc[monthly['Revenue'].idxmax(),'Month']} "
      f"(${monthly['Revenue'].max():,.0f})  |  "
      f"Lowest month: {monthly.loc[monthly['Revenue'].idxmin(),'Month']} "
      f"(${monthly['Revenue'].min():,.0f})")
