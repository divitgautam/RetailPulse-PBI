# Reconciliation

Every headline number on the dashboard, recomputed independently from the source workbook by
`_build/reconcile.py` (no shared code with the analysis pipeline or the Power BI model). Re-run after any data change.

Rules re-derived: customers deduplicated on `customer_id` keeping the most complete row, stub rows dropped; revenue excludes
Cancelled and Returned orders; net sales = price × quantity × (1 − item discount) × (1 − order discount), before tax and
shipping; customer type counts every placed order (1 = one-time, 2+ = recurring); per-customer profit divides by *active*
customers (at least one revenue order), so one-time buyers whose only order was cancelled are not in the denominator
(per buyer of any status it would be ₹0.66 L, not ₹0.68 L); PPAC compares Jan–Oct with Jan–Oct.

**Result: 31 of 31 match.** Forecast figures (page 5) come from the simulation outputs and are
checked in `analysis/03_forecast.ipynb`, not here.

| Check | Report | Recomputed | |
|---|---|---|---|
| Registered customers (clean) | 300 | 300 | ok |
| Buying customers | 220 | 220 | ok |
| Never ordered | 80 | 80 | ok |
| Repeat rate | 52.7% | 52.7% | ok |
| Recurring / one-time buyers | 116 vs 104 | 116 vs 104 | ok |
| Orders per buyer | 1.84 | 1.84 | ok |
| Buyers with 3+ orders | 20% | 20% | ok |
| Buyers by order count 1/2/3/4+ | 104/71/27/18 | 104/71/27/18 | ok |
| Profit from recurring buyers | 76.2% | 76.2% | ok |
| Profit per active recurring / one-time buyer | ₹1.88 L vs ₹0.68 L | ₹1.88 L vs ₹0.68 L | ok |
| Recurring share of profit 2023 / 2025 | 70% / 79% | 70% / 79% | ok |
| Repeat rate Retail / Wholesale | 54% / 49% | 54% / 49% | ok |
| Last sign-up date | 25 Sep 2024 | 25 Sep 2024 | ok |
| New buyers by year | 128→64→28 | 128→64→28 | ok |
| Gross profit | ₹2.86 Cr | ₹2.86 Cr | ok |
| Net sales | ₹10.82 Cr | ₹10.82 Cr | ok |
| Gross margin | 26.5% | 26.5% | ok |
| Discount rate | 9.7% | 9.7% | ok |
| Top category gross profit | Beauty ₹76.5 L | Beauty ₹76.5 L | ok |
| Lowest category gross profit | Home & Kitchen ₹48.1 L | Home & Kitchen ₹48.1 L | ok |
| Margin high / low | Sports 27.3% / Electronics 25.3% | Sports 27.3% / Electronics 25.3% | ok |
| Top subcategory | Serum ₹22.3 L | Serum ₹22.3 L | ok |
| Margin at 0/5/10/15% item discount | 30.4/27.3/21.1/17.1 | 30.4/27.3/21.1/17.1 | ok |
| PPAC 2025 (Jan-Oct) | ₹92,868 | ₹92,868 | ok |
| PPAC target (2024 Jan-Oct + 5%) | ₹98,816 | ₹98,816 | ok |
| PPAC vs last year | -1.3% | -1.3% | ok |
| Active customers 2023/2024/2025 | 108/84/90 | 108/84/90 | ok |
| Orders per active customer 2025 | 1.27 | 1.27 | ok |
| Average order value 2025 | ₹2,73,413 | ₹2,73,413 | ok |
| Gross margin 2025 (Jan-Oct) | 26.8% | 26.8% | ok |
| PPAC 2025 Retail / Wholesale | ₹96,563 / ₹79,061 | ₹96,563 / ₹79,061 | ok |
