import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
df = pd.read_csv("/home/claude/ecommerce_project/data/online_retail_clean.csv", parse_dates=["InvoiceDate"])
df = df[df["CustomerType"] == "Registered"]      # RFM only makes sense for known customers

snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("Revenue", "sum"),
).reset_index()

# Score each dimension into quartiles 1 (worst) - 4 (best).
# Recency is reversed: a SMALL number of days is GOOD, so low recency -> high score.
rfm["R_score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M_score"] = pd.qcut(rfm["Monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
rfm["RFM_Score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

def segment(row):
    if row.R_score >= 3 and row.F_score >= 3 and row.M_score >= 3:
        return "Champions"
    if row.F_score >= 3 and row.M_score >= 3:
        return "Loyal Customers"
    if row.R_score >= 3 and row.F_score <= 2:
        return "New / Occasional"
    if row.R_score <= 2 and row.F_score >= 3:
        return "At Risk"
    if row.R_score <= 2 and row.F_score <= 2 and row.M_score <= 2:
        return "Lost / Churned"
    return "Needs Attention"

rfm["Segment"] = rfm.apply(segment, axis=1)
rfm.to_csv("/home/claude/ecommerce_project/data/rfm_segments.csv", index=False)

summary = rfm.groupby("Segment").agg(
    customers=("CustomerID", "count"),
    total_revenue=("Monetary", "sum"),
    avg_revenue=("Monetary", "mean"),
).sort_values("total_revenue", ascending=False)
summary["pct_of_customers"] = (summary["customers"] / summary["customers"].sum() * 100).round(1)
summary["pct_of_revenue"] = (summary["total_revenue"] / summary["total_revenue"].sum() * 100).round(1)

print(summary.to_string())

# Chart: revenue contribution by segment
plt.figure(figsize=(8, 4.5))
order = summary.index
sns.barplot(x=summary["total_revenue"], y=order, color="#7C90A0")
plt.title("Revenue by Customer Segment (RFM)")
plt.xlabel("Total Revenue ($)")
plt.tight_layout()
plt.savefig("/home/claude/ecommerce_project/charts/05_rfm_segments.png", dpi=140)
plt.close()
