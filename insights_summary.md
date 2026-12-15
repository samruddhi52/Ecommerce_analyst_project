# Retail Sales & Customer Analysis — Executive Summary

**Period:** Dec 2023 – Nov 2024 | **Total revenue:** $2,286,566 | **Orders:** 6,748 | **AOV:** $338.85

## Key findings

1. **A small core of customers drives most of the business.** "Champions" (highest
   recency, frequency, and spend) are 35.8% of customers but generate **80.7% of
   revenue**. Losing even a handful of them would hurt disproportionately.

2. **A third of registered customers have gone cold.** The "Lost / Churned" segment
   is 34.2% of the customer base but only 4.1% of revenue — mostly low, one-time
   spenders rather than lapsed high-value buyers.

3. **Strong, predictable holiday seasonality.** November and December each generate
   roughly double a normal month's revenue ($329.8K and $357.1K vs. a ~$160K average
   in other months) — inventory and staffing should be planned around this, not just
   marketing spend.

4. **Garden and Stationery are the top categories** (17.2% and 14.7% of revenue),
   while **Lighting is the weakest** (7.8%) despite a similar-sized catalog — worth
   investigating whether this is an assortment, pricing, or visibility issue.

5. **Revenue is heavily UK-concentrated** (61% of total), with France and Germany a
   distant second and third (10% and 9%) — meaningful markets already, but under-
   penetrated relative to the UK.

6. **Cancellation rate is a healthy 3.05%** of invoices — not currently a red flag,
   but worth a monthly check since it's an easy early signal of checkout or product
   quality issues.

## Recommendations

- **Protect the Champions segment** with a loyalty perk or early-access program;
  even a 5% lift in retention here is worth more than most acquisition spend.
- **Don't broadly discount to win back "Lost / Churned" customers** — their
  historic value is low. Instead, test a small win-back offer only on the subset
  that *used to* spend above the median before lapsing, and measure response rate
  before scaling.
- **Shift a portion of marketing/inventory budget toward Garden and Stationery**,
  and audit Lighting's pricing and product photography before cutting the category.
- **Start holiday inventory build-up by September**, not November, given how sharply
  Q4 demand steps up.
- **Pilot localized campaigns in France and Germany** — they're already the #2 and
  #3 markets organically, suggesting demand exists without dedicated marketing yet.

## Method notes

- Cancelled orders, non-positive quantities/prices, and duplicate line items were
  removed before any revenue analysis (see `scripts/03_clean_data.py`).
- Customer segments come from an RFM (Recency, Frequency, Monetary) model scored in
  quartiles; see `scripts/05_rfm_segmentation.py` for the exact scoring logic.
- Dataset is synthetic (see README) — treat the *findings* as illustrative of the
  method, not as real business facts.
