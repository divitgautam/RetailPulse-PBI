# Analysis gallery: RetailPulse-PBI

Every chart in the analysis, with the one finding it supports. Numbers reconcile with the dashboard
(`docs/reconciliation.md`, 31 of 31); intervals and tests are explained in `docs/data_science_review.md`.
The data look generated (chart 6), so findings are hypotheses and recommendations are framed as tests.

## Data science review (`analysis/05_data_science.ipynb`)

| # | Chart | Finding |
|---|---|---|
| 1 | ![](ds/q1_repeat_rate.png) | About half of buyers come back: 52.7% (95% CI 46.1% to 59.2%). Retail vs Wholesale (+4.9 pp, CI -12 to +22) shows no detectable gap. |
| 2 | ![](ds/q2_recurring_multiplier.png) | Recurring buyers are worth 2.8x per buyer but only 1.1x per order (CI 0.93 to 1.34): the value is in a second order, not bigger orders. |
| 3 | ![](ds/q3_ppac_change.png) | PPAC's -1.3% change is noise: the interval runs from -27% to +36% and contains the +5% target. |
| 4 | ![](ds/q4_discount_volume.png) | Discounts cut margin by arithmetic and are not associated with more units per line (1.36 at 0% vs 1.39 at 15%, p = 0.75). |
| 5 | ![](ds/q5_category_margin.png) | Category margins sit within 2.0 points (25.3% to 27.3%) and every interval overlaps. |
| 6 | ![](ds/q6_synthetic_check.png) | The data look generated: flat weekdays (p = 0.53) and no correlation above 0.07 between price, quantity, discount and tax. |

## Deep dives (`analysis/06_deep_dives.ipynb`)

| # | Chart | Finding |
|---|---|---|
| 7 | ![](ds/q7_driver_decomposition.png) | 2024's 21% profit drop came from 24 fewer active customers (-₹22.3 L) and a thinner margin (-₹9.5 L); 2025's +6% is six more customers, the rest is noise. |
| 8 | ![](ds/q8_bridge_2024_2025.png) | The 2024 to 2025 bridge (volume +2.4, mix +0.9, discount 0.0, product mix +1.2, ₹ L) has no component distinguishable from zero. |
| 9 | ![](ds/q9_cancellation_drivers.png) | Orders with a 15% order discount cancel more often (10% vs 2%, p = 0.03), but with five drivers tested that is not past the corrected bar (p < 0.01). |
| 10 | ![](ds/q10_concentration_null.png) | Profit is no more concentrated than chance: Gini 0.44 vs 0.42 under a fair null where every customer keeps one order. |
| 11 | ![](ds/q11_stock_vs_sales.png) | Stock does not track sales (rho -0.09; median 155 years of demand): rejected for inventory analysis. |
| 12 | ![](ds/q12_test_sizing.png) | No lever can be A/B-tested at about 11 orders a month: the discount cap needs 1,113 orders per arm (~17 years). |

## Audit, EDA, forecast and customer models (`analysis/01` to `04`)

| Chart | Finding |
|---|---|
| ![](../analysis/output/figures/q02_missing_customers.png) | Missing cells sit in a handful of customer rows; duplicates and stub rows are fixed in Power Query (audit q1-q2). |
| ![](../analysis/output/figures/q09_list_margin.png) | List margins before discounts range from 15% to 54% by product, with similar spreads in every category. |
| ![](../analysis/output/figures/q18_units_by_segment.png) | Wholesale buyers do not buy in bulk: 4.8 units per order vs 5.1 for Retail. |
| ![](../analysis/output/figures/q19_monthly_trend.png) | About 11 revenue orders and ₹8.4 L gross profit a month, with large month-to-month swings (CV 41%). |
| ![](../analysis/output/figures/q19_stl.png) | STL seasonal strength 0.62, but from fewer than three yearly cycles, so the season (best March, weakest November) is unconfirmed. |
| ![](../analysis/output/figures/q21_aov_drivers.png) | Order value tracks basket size (correlation 0.70 with units per order) about as much as price per unit (0.67). |
| ![](../analysis/output/figures/q22_cohort_heatmap.png) | 10% of buyers order again within 90 days, 34% within a year; cohorts are small (n = 3 to 39). |
| ![](../analysis/output/figures/q23_km_second_order.png) | Median gap to a second order is 254 days (Kaplan-Meier, censoring handled). |
| ![](../analysis/output/figures/q24_acquisition.png) | Sign-ups stopped on 25 Sep 2024; new buyers fell 128 → 64 → 28 by year. |
| ![](../analysis/output/figures/q26_rfm.png) | RFM tiers describe history (Champions hold 31% of profit) but carry no signal beyond chance (chart 10). |
| ![](../analysis/output/figures/q29_pareto.png) | Profit is spread across products: the top 20% earn 49%, and 91 of 200 products make 80%. |
| ![](../analysis/output/figures/q32_discount_erosion.png) | Margin falls with item discount in every category (largest drop: Fashion, 16 points). |
| ![](../analysis/output/figures/q37_backtest.png) | The forecast backtest on six held-out months stays inside the 80% band. |
| ![](../analysis/output/figures/q37_forecast.png) | 2026 gross profit about ₹96.9 L (80% range ₹80 L to ₹115 L) with no new sign-ups. |
| ![](../analysis/output/figures/q43_bgnbd_holdout.png) | BG/NBD predicted 38 repeat orders in the holdout vs 47 actual; buyers behave alike (dispersion 1.03). |
| ![](../analysis/output/figures/q44_clv.png) | Expected 12-month gross profit from existing buyers is about ₹69.7 L (median ₹31,897 per buyer). |

## Considered and rejected

- **Inventory and stock cover:** `stock_quantity` is unrelated to sales (chart 11); it needs a dated stock extract first.
- **Price effects and elasticity:** every product has one price for the whole period.
- **Shipping tiers:** no tier field; implied shipping is ₹0 to ₹300 per order.
- **Returns:** 6 returned lines are too few to analyse.
- **Cross-sell recommendations:** category lift is 0.92 to 1.05 (EDA q30): categories are bought independently.
- **A custom report tooltip:** report-page tooltips did not render in the Desktop build used; the charts keep the
  standard tooltip and right-click drill-through.
