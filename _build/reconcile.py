"""Independent re-computation of every headline number on the dashboard, straight from the source workbook.

    python _build/reconcile.py            # prints the table, writes docs/reconciliation.md, exit 1 on any mismatch

Deliberately does NOT import analysis/src/metrics.py or read the clean parquet files: it re-derives the business rules
(dedupe, revenue statuses, discounts, customer types) on its own, so a bug in the pipeline cannot hide in both places.
Expected values are the numbers printed on the report pages (docs/dashboard/RetailPulse-PBI.pdf), compared at the
precision they are displayed with. Source path: SOURCE_XLSX env var, else the SourceWorkbook parameter of the model."""
import os, re, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
expr = (ROOT / "RetailPulse-PBI.SemanticModel/definition/expressions.tmdl").read_text(encoding="utf-8")
SRC = Path(os.environ.get("SOURCE_XLSX") or re.search(r'expression SourceWorkbook = "([^"]+)"', expr).group(1))

x = pd.read_excel(SRC, sheet_name=None)
cust, prod, oi = x["Customers"], x["Products"], x["Order_Items"]

# --- rules, re-derived ------------------------------------------------------------------------------------------
c = cust.dropna(subset=["customer_id"]).copy()
c["_n"] = c.notna().sum(axis=1)
c = c.sort_values(["customer_id", "_n"], ascending=[True, False]).drop_duplicates("customer_id")
c = c[~(c["email"].isna() & c["join_date"].isna() & c["segment"].isna())]          # stub rows: only an ID and a name
c = c[["customer_id", "join_date", "state", "segment"]]                               # no personal fields beyond this point

L = oi.merge(prod[["product_id", "category", "subcategory", "cost_price"]], on="product_id")
L["order_date"] = L.groupby("order_id")["order_date"].transform(lambda s: s.dropna().iloc[0] if s.notna().any() else pd.NaT)
L["gross"] = L["unit_price"] * L["quantity"]
L["net"] = L["gross"] * (1 - L["item_discount_percent"] / 100) * (1 - L["discount_percent"] / 100)
L["gp"] = L["net"] - L["cost_price"] * L["quantity"]
L["year"] = L["order_date"].dt.year
R = L[~L["order_status"].isin(["Cancelled", "Returned"])]                            # revenue lines

orders_per_cust = L.groupby("customer_id")["order_id"].nunique()                    # every placed order counts for type
rec_ids = orders_per_cust[orders_per_cust >= 2].index
one_ids = orders_per_cust[orders_per_cust == 1].index

LAKH, CR = 1e5, 1e7
gp, ns = R["gp"].sum(), R["net"].sum()


def ppac(y, months=10):
    r = R[(R["year"] == y) & (R["order_date"].dt.month <= months)]
    act = r["customer_id"].nunique()
    return r["gp"].sum() / act, act, r["order_id"].nunique() / act, r["net"].sum() / r["order_id"].nunique(), r["gp"].sum() / r["net"].sum()


p23, p24, p25 = ppac(2023), ppac(2024), ppac(2025)
seg = c.set_index("customer_id")["segment"]
rr = (orders_per_cust >= 2).groupby(seg.reindex(orders_per_cust.index)).mean()
r25 = R[(R["year"] == 2025)]
seg_ppac = {s: g["gp"].sum() / g["customer_id"].nunique() for s, g in r25.assign(seg=r25["customer_id"].map(seg)).groupby("seg")}
first_year = L.groupby("customer_id")["order_date"].min().dt.year.value_counts().sort_index()
cat = R.groupby("category").agg(net=("net", "sum"), gp=("gp", "sum"))
cat["margin"] = cat["gp"] / cat["net"]
sub = R.groupby("subcategory")["gp"].sum()
disc = R.groupby("item_discount_percent").apply(lambda g: g["gp"].sum() / g["net"].sum())
share_y = {y: R[(R["year"] == y) & R["customer_id"].isin(rec_ids)]["gp"].sum() / R[R["year"] == y]["gp"].sum() for y in (2023, 2025)}

# (check, shown on the report, computed, display format)
P = lambda v, d=1: f"{v * 100:.{d}f}%"
checks = [
    ("Registered customers (clean)", "300", f"{len(c)}"),
    ("Buying customers", "220", f"{L['customer_id'].nunique()}"),
    ("Never ordered", "80", f"{len(c) - c['customer_id'].isin(L['customer_id']).sum()}"),
    ("Repeat rate", "52.7%", P(len(rec_ids) / len(orders_per_cust))),
    ("Recurring / one-time buyers", "116 vs 104", f"{len(rec_ids)} vs {len(one_ids)}"),
    ("Orders per buyer", "1.84", f"{orders_per_cust.mean():.2f}"),
    ("Buyers with 3+ orders", "20%", P((orders_per_cust >= 3).mean(), 0)),
    ("Buyers by order count 1/2/3/4+", "104/71/27/18", "/".join(str(v) for v in orders_per_cust.clip(upper=4).value_counts().sort_index())),
    ("Profit from recurring buyers", "76.2%", P(R[R["customer_id"].isin(rec_ids)]["gp"].sum() / gp)),
    # per ACTIVE buyer (at least one revenue order), as the model does: a one-time buyer whose only order was cancelled
    # has no profit and is not in the denominator
    ("Profit per active recurring / one-time buyer", "₹1.88 L vs ₹0.68 L",
     "₹{:.2f} L vs ₹{:.2f} L".format(*(R[R['customer_id'].isin(ids)]['gp'].sum() / R[R['customer_id'].isin(ids)]['customer_id'].nunique() / LAKH
                                      for ids in (rec_ids, one_ids)))),
    ("Recurring share of profit 2023 / 2025", "70% / 79%", f"{P(share_y[2023], 0)} / {P(share_y[2025], 0)}"),
    ("Repeat rate Retail / Wholesale", "54% / 49%", f"{P(rr['Retail'], 0)} / {P(rr['Wholesale'], 0)}"),
    ("Last sign-up date", "25 Sep 2024", f"{c['join_date'].max():%d %b %Y}".lstrip("0")),
    ("New buyers by year", "128→64→28", "→".join(str(v) for v in first_year)),
    ("Gross profit", "₹2.86 Cr", f"₹{gp / CR:.2f} Cr"),
    ("Net sales", "₹10.82 Cr", f"₹{ns / CR:.2f} Cr"),
    ("Gross margin", "26.5%", P(gp / ns)),
    ("Discount rate", "9.7%", P(1 - ns / R["gross"].sum())),
    ("Top category gross profit", "Beauty ₹76.5 L", f"{cat['gp'].idxmax()} ₹{cat['gp'].max() / LAKH:.1f} L"),
    ("Lowest category gross profit", "Home & Kitchen ₹48.1 L", f"{cat['gp'].idxmin()} ₹{cat['gp'].min() / LAKH:.1f} L"),
    ("Margin high / low", "Sports 27.3% / Electronics 25.3%", f"{cat['margin'].idxmax()} {P(cat['margin'].max())} / {cat['margin'].idxmin()} {P(cat['margin'].min())}"),
    ("Top subcategory", "Serum ₹22.3 L", f"{sub.idxmax()} ₹{sub.max() / LAKH:.1f} L"),
    ("Margin at 0/5/10/15% item discount", "30.4/27.3/21.1/17.1", "/".join(f"{v * 100:.1f}" for v in disc)),
    ("PPAC 2025 (Jan-Oct)", "₹92,868", f"₹{p25[0]:,.0f}"),
    ("PPAC target (2024 Jan-Oct + 5%)", "₹98,816", f"₹{p24[0] * 1.05:,.0f}"),
    ("PPAC vs last year", "-1.3%", P(p25[0] / p24[0] - 1)),
    ("Active customers 2023/2024/2025", "108/84/90", f"{p23[1]}/{p24[1]}/{p25[1]}"),
    ("Orders per active customer 2025", "1.27", f"{p25[2]:.2f}"),
    ("Average order value 2025", "₹2,73,413", "₹" + f"{p25[3]:,.0f}"),
    ("Gross margin 2025 (Jan-Oct)", "26.8%", P(p25[4])),
    ("PPAC 2025 Retail / Wholesale", "₹96,563 / ₹79,061", f"₹{seg_ppac['Retail']:,.0f} / ₹{seg_ppac['Wholesale']:,.0f}"),
]


def indian(s):   # 273,413 -> 2,73,413 (the report uses the Indian grouping for rupee amounts)
    def fix(m):
        d = m.group(0).replace(",", "")
        head, tail = d[:-3], d[-3:]
        return (re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail) if head else tail
    return re.sub(r"(?<=₹)\d[\d,]{3,}", fix, s)


rows, bad = [], 0
for name, shown, got in checks:
    ok = shown == got or shown == indian(got)
    bad += not ok
    rows.append((name, shown, indian(got), "ok" if ok else "MISMATCH"))
w = max(len(r[0]) for r in rows)
for r in rows: print(f"{r[3]:9} {r[0]:{w}}  report {r[1]:34} recomputed {r[2]}")
md = ["# Reconciliation", "", "Every headline number on the dashboard, recomputed independently from the source workbook by",
      "`_build/reconcile.py` (no shared code with the analysis pipeline or the Power BI model). Re-run after any data change.", "",
      "Rules re-derived: customers deduplicated on `customer_id` keeping the most complete row, stub rows dropped; revenue excludes",
      "Cancelled and Returned orders; net sales = price × quantity × (1 − item discount) × (1 − order discount), before tax and",
      "shipping; customer type counts every placed order (1 = one-time, 2+ = recurring); per-customer profit divides by *active*",
      "customers (at least one revenue order), so one-time buyers whose only order was cancelled are not in the denominator",
      "(per buyer of any status it would be ₹0.66 L, not ₹0.68 L); PPAC compares Jan–Oct with Jan–Oct.", "",
      f"**Result: {len(rows) - bad} of {len(rows)} match.** Forecast figures (page 5) come from the simulation outputs and are",
      "checked in `analysis/03_forecast.ipynb`, not here.", "", "| Check | Report | Recomputed | |", "|---|---|---|---|"]
md += [f"| {a} | {b} | {c_} | {d} |" for a, b, c_, d in rows]
(ROOT / "docs/reconciliation.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"\n{len(rows) - bad}/{len(rows)} match -> docs/reconciliation.md")
sys.exit(1 if bad else 0)
