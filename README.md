# RetailPulse-PBI: Customer Retention, Profitability and 2026 Forecast

An end-to-end analysis of an online retail business (1,500 order lines, 405 orders, Jan 2023 to Oct 2025), built in **Power BI** and **Python**.
It answers three business questions, audits the data, explores it, forecasts 2026 and sizes the profit levers.

![Approach](docs/approach_diagram.png)

---

## The brief, answered

| Question | Answer |
|---|---|
| **1. One-time vs recurring customers** | 104 one-time and 116 recurring (52.7% repeat rate). Recurring customers generate **76% of gross profit**, about **2.8x** a one-time buyer. |
| **2. Profit by product category** | Beauty ₹76.5 L (27%), Sports ₹59.2 L, Electronics ₹51.6 L, Fashion ₹51.1 L, Home & Kitchen ₹48.1 L. Margins sit at 25–27%; Electronics is the thinnest. |
| **3. A KPI linking behaviour and profit** | **Profit per Active Customer (PPAC)** = orders per customer × average order value × gross margin. 2025 YTD: ₹92,868, 6% below its target (last year + 5%). |

## Key findings

![Key insights](docs/key_insights.png)

1. **Sign-ups stopped on 25 Sep 2024.** New buyers fell 128 → 64 → 28, yet like-for-like (Jan–Oct) profit rose 6% in 2025. The customer base is healthy; the funnel is empty.
2. **Customers return slowly but steadily.** The median gap to a second order is 254 days, and 54% return within 2 years. Silence is not churn.
3. **Every buyer behaves alike.** Repeat buying follows a single shared rate of about 3.6% a month (dispersion test 1.03), so propensity scores and churn flags have no predictive power here.
4. **Discounts cost margin and buy no loyalty.** Margin is 30% at 0% item discount and 17% at 15%. All 29 loss-making lines stack two discounts, and a discounted first order does not raise repeat rates.
5. **2026 forecast: about ₹1 crore of gross profit** (80% range ₹80–115 L), from a customer-level simulation backtested on held-out months. Chance of hitting the PPAC target without action: 20–24%.

### Profit levers for 2026

| Lever | Gross profit uplift | Cost |
|---|---|---|
| Cap item discounts at 10%, no stacking | +₹9–12 L | None |
| Convert 20% of the 80 never-ordered sign-ups | +₹11–16 L | Low |
| Raise repeat rate 53% → 60% | +₹12 L (lowers PPAC, so read the KPI with total profit) | Low–medium |
| Restart sign-ups at the 2024 pace | +₹11 L | Marketing spend |

---

## Power BI report

Five pages in the InXiteOut palette (navy `#030734`, violet `#682EFF`, lilac `#CD83FF`):

| Page | What it shows |
|---|---|
| 1. Retention | Buyers, repeat rate and profit share with context lines; new buyers by quarter (sign-ups stopped 25 Sep 2024); order frequency; profit per customer; retention by segment |
| 2. Profit | Gross profit and margin by category (two sorted bar charts), category P&L, margin by item discount |
| 3. KPI | PPAC with ▲▼ change lines for each driver, PPAC vs target by quarter, PPAC by segment, like-for-like driver table |
| 4. Insights | Eight ranked findings and the data/model notes |
| 5. Forecast | 2026 forecast by acquisition scenario with P10–P90 bands and a backtest, four sized levers, recommended plan |
| Category detail | Drill-through page: right-click a category for its subcategories, discounts, quarterly trend and top products |
| Clear slicers | Button on pages 1-3 that resets every slicer on the page (the category charts use Power BI's standard tooltip with right-click drill-through) |

**Report design (v3, scored 10/10 on [a 10-point dashboard scorecard](docs/review/scorecard.md), up from 6.25 and 9.75; no score caps):**
- **Titles:** every page and chart title states its finding, and 18 title measures keep the numbers in step with the Segment, State, Year and Scenario slicers.
- **Units:** Indian units throughout: rupees under ₹1 L, then ₹ L (lakh) and ₹ Cr (crore).
- **Cards:** every KPI card has a ▲▼ change line (like-for-like Jan–Oct vs last year, or vs target) or a context line.
- **Honest charts:** no dual-axis charts, and lines are straight rather than smoothed.
- **Every page:** a footer with the source, refresh date and caveats, plus a page navigator; pages 1-3 also have a Clear slicers button.
- **Checked before every Desktop open:** one preflight command runs a model lint, two Best Practice Analyzer rule sets, a layout check that
  measures every title and change line, and a data-cache check; every dynamic title was also evaluated in the live model for every slicer combination.
- **Accessibility:** alt text on all 115 visuals, AA-contrast captions and status colours, colours checked with a colour-blindness simulation, and a phone layout for each page (one KPI card per row).
- **Verified in Desktop:** drill-through and phone layout ([screenshots](docs/review/)), Clear slicers by hand. A custom report-page tooltip was removed because it did not render in the Desktop build used.

| | | |
|---|---|---|
| ![Retention](docs/dashboard/01_customer_retention.png) | ![Category](docs/dashboard/02_category_profitability.png) | ![KPI](docs/dashboard/03_kpi_profit_per_customer.png) |
| ![Insights](docs/dashboard/04_key_insights.png) | ![Forecast](docs/dashboard/05_forecast_levers.png) | |

**Model** (generated by [`_build/make_semantic_model.py`](_build/make_semantic_model.py)):
- Star schema: an `Order_Items` fact table with `Customers`, `Products` and `Date` dimensions.
- 170 DAX measures in `_Measures`, organised in 7 display folders (6 holds the card text and change lines, 7 the title measures).
- Every visible table, column and measure has a description.
- Best Practice Analyzer: 27 of 27 rules pass ([results](docs/review/bpa_results.json)), and Tabular Editor's 71 Microsoft rules report no failures (fact columns hidden, documented exceptions only).
- Auto date/time is off; there is one marked `Date` table.

**Data fixes in Power Query:**
- Deduplicate customers, keeping the most complete row.
- Drop one stub record.
- Drop names, emails and phone numbers after deduplication; the report doesn't need them.
- Fill missing order dates from their own order.
- Compute line amounts (gross amount, net sales, COGS, gross profit) and the discount bands at load.

**Profit definition:** net sales = unit price × quantity × (1 − item discount) × (1 − order discount), excluding tax and shipping. COGS = cost price × quantity. Cancelled and returned orders are excluded from sales and profit. **Customer type** (one-time vs recurring) counts every placed order, including cancelled and returned ones; excluding them gives 103 one-time vs 113 recurring (52.3%), 74.1% of profit, about 2.6x.

## Python analysis

| Notebook | Questions | Report |
|---|---|---|
| `00_load_clean` | Loads, cleans, and **asserts totals match Power BI** | — |
| `01_audit` | Q1–18: 20 data-quality checks | [audit_report.md](analysis/audit_report.md) |
| `02_eda` | Q19–36: trends, cohorts, survival curve, RFM, basket, discounts | [eda_report.md](analysis/eda_report.md) |
| `03_forecast` | Q37–42: customer-base simulation, backtest, scenarios | [forecast_report.md](analysis/forecast_report.md) |
| `04_customer_models` | Q43–48: BG/NBD, Gamma-Gamma CLV, churn test, lever scenarios | [customer_models_report.md](analysis/customer_models_report.md) |
| `05_data_science` | How sure is each dashboard claim? Intervals, tests, effect sizes | [data_science_review.md](docs/data_science_review.md) |
| `06_deep_dives` | Root cause of the 2024 drop, 2024→2025 bridge, cancellations, concentration vs a fair null, stock, test sizing | [data_science_review.md](docs/data_science_review.md) |

All 48 original questions are listed in [analysis_questions.md](analysis_questions.md). Business rules live in one place, [`analysis/src/metrics.py`](analysis/src/metrics.py), and mirror the DAX definitions; [`_build/reconcile.py`](_build/reconcile.py) recomputes all 31 dashboard numbers independently ([31 of 31 match](docs/reconciliation.md)).

### What the analysis adds to the dashboard

The data science review asks how sure each dashboard claim is. Every chart is in the [analysis gallery](docs/analysis_gallery.md).

- **"Recurring buyers earn 2.8x" is about order count.** Per order, recurring buyers earn only 1.1x (95% CI 0.93 to 1.34), so the lever is a second order, not a bigger basket.
- **Discounts give margin away.** Margin falls with discount by arithmetic, and deeper discounts sell no more units (1.36 per line at 0% item discount vs 1.39 at 15%, p = 0.75).
- **2024's 21% profit drop (Jan–Oct vs Jan–Oct) was customers and margin.** An exact driver split shows 24 fewer active customers (−₹22.3 L) and a thinner margin (−₹9.5 L); 2025's recovery is six more customers, the rest is noise.
- **Some dashboard movements are noise.** PPAC's −1.3% has a 95% interval of −27% to +36%, Retail vs Wholesale repeat rates do not differ, and profit is no more concentrated than a fair random baseline (Gini 0.44 vs 0.42).
- **No lever can be A/B-tested at this volume.** At about 11 orders a month, a discount-cap test would need 1,113 orders per arm (~17 years), so the review recommends a monitored rollout with a pre-registered stop rule, and learning pilots for the CRM ideas.

| | |
|---|---|
| ![Per buyer vs per order](docs/ds/q2_recurring_multiplier.png) | ![Discounts and volume](docs/ds/q4_discount_volume.png) |
| ![Driver decomposition](docs/ds/q7_driver_decomposition.png) | ![Test sizing](docs/ds/q12_test_sizing.png) |

---

## Repository layout

```
RetailPulse-PBI.pbip            Power BI project (open this in Power BI Desktop)
RetailPulse-PBI.SemanticModel/  Model as TMDL: tables, DAX measures, Power Query, relationships
RetailPulse-PBI.Report/         Report as PBIR JSON: pages, visuals, theme
analysis/                       Notebooks, reports, shared metrics module, outputs and figures
_build/                         Generators for the model (TMDL), report pages (PBIR) and LinkedIn visuals
docs/                           Dashboard images, data science review and charts (ds/), analysis gallery, reconciliation, LinkedIn post
```

## How to run

**Data.** The source workbook `Online Sales Data.xlsx` is not committed. Put it in `data/` (or set `INXITE_RAW_XLSX`) for Python.

**Power BI.**
1. Open `RetailPulse-PBI.pbip` in Power BI Desktop (Developer Mode / PBIP support).
2. In **Transform data → Manage Parameters**, set `ProjectFolder` to the folder you cloned this repo into, and `SourceWorkbook` to the full path of your copy of the workbook. Every query reads its path from these two parameters.
3. Refresh.

**Python.**

```bash
pip install -r requirements.txt
python _build/prepare.py             # clean tables without personal fields
python _build/reconcile.py           # recompute the 31 dashboard numbers independently
python analysis/_make_notebooks.py   # build and execute notebooks 00-06 from analysis/_cells (about 3 minutes)
```

The notebooks are generated from the cell files in `analysis/_cells/`, so edit those and rebuild rather than editing the notebooks directly.

## Caveats

- The dataset shows signs of being **synthetic**: every email is on `example.com`, tax rates vary randomly within a product type, SKU prefixes don't match categories, and buyers are statistically identical. The methods transfer to real data; the specific numbers are illustrative.
- Customer-level outputs (scores, churn lists) are excluded from the repository on purpose, and names, emails and phones are dropped before any analysis.

## Tools

Power BI Desktop (DAX, Power Query, TMDL/PBIR) · Python (pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib, seaborn) · Jupyter
