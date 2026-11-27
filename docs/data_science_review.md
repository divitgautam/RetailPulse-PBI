# Data science review: RetailPulse-PBI

How sure we can be about each claim on the dashboard, what the data cannot tell us, and which recommendations can
actually be tested. Every number comes from an executed notebook (`analysis/05_data_science.ipynb`,
`analysis/06_deep_dives.ipynb`, earlier ones where cited) and every headline figure reconciles with the report
(`docs/reconciliation.md`, 31 of 31). Charts: `docs/ds/`.

## 0. Read this first: what the diagnostics say about the data

The dataset behaves like generated data. That does not make the dashboard wrong, but it changes how to read it: most
patterns are noise, nulls are expected, and every recommendation is a hypothesis.

| Diagnostic | Result | Reading |
|---|---|---|
| Orders by weekday | uniform (chi-square p = 0.53) | Real retail has weekly cycles |
| Correlation among price, quantity, discount, tax | no Spearman rho above 0.07 | Fields drawn independently |
| Orders per customer vs a single shared rate | dispersion 1.03, p = 0.37 (notebook 04) | No loyal / occasional split |
| Profit concentration vs a fair random null | Gini 0.44 vs 0.42 (null 95% band 0.39 to 0.45) | No concentration beyond chance |
| Stock vs units sold | rho -0.09, median cover 155 years | `stock_quantity` is not a stock level |
| Quantity per line | 76% single units | Plausible; not uniform |
| Stored vs recomputed totals | 31 of 31 headline numbers match | The numbers themselves are sound |

## 1. Questions, methods, results

### A. Customers and retention

| Claim on the dashboard | Method | Result (95% CI) | What it changes |
|---|---|---|---|
| 53% of buyers came back | Wilson | 52.7% (46.1% to 59.2%), n = 220 | Quote as "about half" |
| Retail repeats more than Wholesale (54% vs 49%) | Two-proportion, chi-square | +4.9 pp (-12.1 to +21.8), p = 0.70 | No detectable gap; with 41 Wholesale buyers only about 24 pp could be seen |
| Recurring buyers earn 2.8x | Bootstrap over customers | 2.76x per buyer (2.27 to 3.39) but **1.12x per order (0.93 to 1.34)** | The gap is order count, not bigger orders: the lever is a second order |
| PPAC 2025 is 1.3% below 2024 | Bootstrap over customers, Jan to Oct | -1.3% (-27.0% to +36.2%) | Noise; the +5% target is also inside the interval |

### B. Pricing, discounts and categories

| Claim | Method | Result | What it changes |
|---|---|---|---|
| Margin falls from 30% to 17% as item discount rises | Arithmetic check + quantity by discount (Kruskal) | Actual margins sit on the pure-arithmetic line; units per line 1.36 at 0% vs 1.39 at 15%, p = 0.75 | Discounts are associated with no extra volume: they give margin away |
| Margins differ by category (25.3% to 27.3%) | Bootstrap over orders | All five intervals overlap; line-level Kruskal p = 0.04 | A small gap, not a pricing problem |

### C. Why profit moved (Jan to Oct, like-for-like)

| Question | Method | Result | Reading |
|---|---|---|---|
| Why did 2024 fall 21%? | LMDI decomposition GP = customers × orders/customer × order value × margin | Active customers -₹22.3 L (108 → 84), margin -₹9.5 L (-19.3 to -0.6), orders per customer +₹13.2 L (+3.8 to +23.5), order value -₹1.8 L (-16.8 to +12.7) | Lost customers drove the drop; margin also fell |
| Why did 2025 recover 6%? | Same | Active customers +₹5.6 L (84 → 90); the other three cross zero | Six more customers; the rest is noise |
| 2024 → 2025 bridge | Volume / category mix / discount / product mix, bootstrap over orders | +2.4 / +0.9 / +0.0 / +1.2 ₹ L, every interval crosses zero | The +₹4.5 L recovery has no proven driver. List prices never change, so there is no price effect |
| What drives cancellations? | Wilson per level, chi-square per driver | 15% order discount: 10.3% cancelled vs 2.2% at 0% (p = 0.03); payment, segment, basket size and year all p ≥ 0.33 | Not past the Bonferroni bar (0.05 / 5 = 0.01): a hypothesis, tracked as a guardrail |

## 2. What the nulls mean

- **Retail vs Wholesale repeat rate:** the interval allows anything from 12 pp lower to 22 pp higher. The data could not
  have detected a gap below about 24 pp, so "no difference" is not shown, only "no detectable difference".
- **PPAC change:** -27% to +36% is wide enough to contain the target, last year's level and a large fall. One year of about
  90 active customers cannot judge a ±5% target; three years of pooled data would narrow it by roughly √3.
- **Discounts and volume:** units per line are flat within about ±0.1 units across discount levels. A volume response
  smaller than that would not be visible, and discounts were not assigned at random.
- **Bridge 2024 → 2025:** each component's interval spans roughly ±₹10 L around a ₹4.5 L total change; this data cannot
  split a change that small.
- **Concentration:** the observed Gini (0.44) sits inside the fair null's band; RFM tiers describe history but do not
  identify customers who are more valuable than chance would produce.

## 3. Recommendations (illustrative sizing)

Sizes come from notebook 04 scenarios (last 12 months, ₹) and are a size of prize, not a forecast. Levers overlap.

| # | Recommendation | Evidence | Size (illustrative) | How to validate |
|---|---|---|---|---|
| 1 | Cap item discounts at 10% and stop stacking | Discounts buy no units (B); margin falls by arithmetic | +₹8.8 L to +₹12.2 L if volume holds | Monitored rollout with a stop rule (section 4) |
| 2 | Second-order nudge for one-time buyers | Value gap is order count (A); 20% order again within 180 days | +₹11.7 L if repeat rate goes 53% → 60% | Learning pilot; not powered |
| 3 | First-order offer to the 80 never-ordered customers | 80 registered, never bought | +₹10.8 L if 16 convert | Learning pilot; not powered |
| 4 | Find out why sign-ups stopped on 25 Sep 2024 | Customers explain 2024's drop (C) | +₹10.9 L at the 2024 pace | Data question first: was acquisition switched off? |

## 4. Experiment design for the top tests

Power 80%, two-sided alpha 5%, baselines from Nov 2024 to Oct 2025 (`analysis/output/test_designs.csv`, chart
`docs/ds/q12_test_sizing.png`).

| Test | Unit | Metric | Baseline | MDE | Per-arm n | Available | Verdict |
|---|---|---|---|---|---|---|---|
| Discount cap | order | gross profit per order | ₹72,924 (sd ₹61,385) | +10% | 1,113 | about 11 orders a month | About 17 years; six months (32 per arm) detects only +59%. **Monitored rollout** |
| Second-order nudge | one-time buyer | 2nd order within 180 days | 20% (Kaplan-Meier) | +10 pp | 292 | 104 buyers (52 per arm) | Detects only +26 pp. **Learning pilot** |
| First-order offer | registered customer | first order within 90 days | 5% (assumed) | +10 pp | 133 | 80 customers (40 per arm) | Detects only +21.5 pp. **Learning pilot** |

**Discount-cap rollout, pre-registered:** apply the cap to all orders for six months; compare monthly orders, gross
profit per order and cancellation rate with the same months a year earlier. Stop and revert if monthly revenue orders
fall more than 30% below the prior-year month for two months in a row, or
if the cancellation rate exceeds 10%. Read the result as before/after evidence, not a causal estimate.

## 5. Data we would need

1. A dated stock extract (and stock-outs) before any inventory analysis; the current field is unrelated to sales.
2. Acquisition data: sign-up source and marketing spend, to explain why registrations stopped on 25 Sep 2024.
3. Cancellation and return reasons; returns (6 lines) are too few to model.
4. Price history; list prices never change, so price elasticity cannot be estimated.
5. Campaign or contact logs, so a future nudge or offer can be attributed.
6. More volume or a longer history: at 11 orders a month no profit-per-order test can be powered.

## 6. Reproduce

```powershell
python _build/prepare.py           # clean tables without personal fields
python _build/reconcile.py         # 31 headline numbers, independent of the pipeline
python analysis/_make_notebooks.py # builds and executes notebooks 00-06 from analysis/_cells (about 3 minutes)
```

## 7. Deep dives (notebook `analysis/06_deep_dives.ipynb`)

### 7.1 Root cause: the 2024 profit fall
Exact LMDI split (chart `q7_driver_decomposition.png`): customers, then margin. Orders per customer rose and partly offset it.

### 7.2 Cancellations
One association (15% order discount) at p = 0.03 among five drivers; below the corrected bar (chart `q9_cancellation_drivers.png`).

### 7.3 Profit variance 2024 → 2025: volume, mix, discount
No component is distinguishable from zero (chart `q8_bridge_2024_2025.png`).

### 7.4 Concentration and RFM against a fair null
Each customer keeps one order and the rest are dealt at random: Gini 0.44 vs 0.42, top 20% hold 47% vs 43% to 48% at random
(chart `q10_concentration_null.png`).

### 7.5 Considered and rejected
- **Inventory / stock cover:** stock is unrelated to sales (chart `q11_stock_vs_sales.png`).
- **Price effects:** no price history.
- **Shipping tiers:** no tier field; implied shipping is ₹0 to ₹300 per order.
- **Returns:** 6 lines.
- **Cross-sell:** category lift 0.92 to 1.05 (notebook 02, q30): categories are bought independently.
