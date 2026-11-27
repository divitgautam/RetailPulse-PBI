# %% [markdown]
# # 06 · Deep dives: root cause, bridge, concentration, stock and test designs
#
# **A.** Why Jan-Oct gross profit fell 21% in 2024 and recovered 6% in 2025: an exact driver decomposition.
# **B.** The 2024 to 2025 bridge: volume, category mix, discount and product mix.
# **C.** What is associated with cancellations.
# **D-F** (06b, 06c): concentration against a fair null, stock cover, and test designs with per-arm sample sizes.
# Like-for-like throughout: January to October of each year (the data end on 31 Oct 2025).
# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from IPython.display import display
from _setup import *
from scipy import stats

L = pd.read_parquet(DATA / "lines.parquet")
O = pd.read_parquet(DATA / "orders.parquet")
C = pd.read_parquet(DATA / "customers.parquet")
P = pd.read_parquet(DATA / "products.parquet")
L["year"] = L.order_date.dt.year
O["year"] = O.order_date.dt.year
R = L[L.is_revenue & (L.order_date.dt.month <= 10)].copy()          # like-for-like revenue lines
SRC = "Source: Online Sales Data, Jan-Oct of 2023, 2024 and 2025 (revenue orders: cancelled and returned excluded)."
rng = np.random.default_rng(7)
B = 1000
LAKH = 1e5
gp_y = R.groupby("year").gross_profit.sum()
assert round(gp_y[2023] / LAKH, 1) == 99.5 and round(gp_y[2024] / LAKH, 1) == 79.1 and round(gp_y[2025] / LAKH, 1) == 83.6   # EDA q20

# %% [markdown]
# ## A. Driver decomposition: GP = active customers × orders per customer × order value × margin
# LMDI (log-mean Divisia) splits the change exactly: each driver gets `w · ln(x1 / x0)` with `w = ΔGP / ln(GP1 / GP0)`,
# and the four parts add up to the total change. Intervals: 1,000 bootstraps resampling customers within each year
# (customer totals, so the count of active customers is fixed: it is a census and gets no whisker).
# %%
def cust_tot(d):
    """Per-customer totals (orders, net sales, gross profit) as a numpy array."""
    return d.groupby("customer_id").agg(o=("order_id", "nunique"), ns=("net_sales", "sum"), gp=("gross_profit", "sum")).to_numpy()


def drivers(t):
    a = len(t); o, ns, gp = t.sum(axis=0)
    return {"Active customers": a, "Orders per customer": o / a, "Order value": ns / o, "Margin": gp / ns, "_gp": gp}


def lmdi(t0, t1):
    x0, x1 = drivers(t0), drivers(t1)
    w = (x1["_gp"] - x0["_gp"]) / np.log(x1["_gp"] / x0["_gp"])
    return {k: w * np.log(x1[k] / x0[k]) for k in x0 if k != "_gp"}


Y = {y: R[R.year == y] for y in (2023, 2024, 2025)}
T = {y: cust_tot(d) for y, d in Y.items()}
pick = lambda t: t[rng.integers(0, len(t), len(t))]
steps = {}
for y0, y1 in ((2023, 2024), (2024, 2025)):
    est = lmdi(T[y0], T[y1])
    boots = pd.DataFrame([lmdi(pick(T[y0]), pick(T[y1])) for _ in range(B)])
    steps[(y0, y1)] = pd.DataFrame({"effect": est, "lo": boots.quantile(0.025), "hi": boots.quantile(0.975)})
    steps[(y0, y1)].loc["Active customers", ["lo", "hi"]] = np.nan
    assert abs(sum(est.values()) - (gp_y[y1] - gp_y[y0])) < 1
dv = pd.DataFrame({y: drivers(T[y]) for y in T}).T
display(dv.round(3)); display(pd.concat(steps, names=["from", "to"]).div(LAKH).round(1))

fig = blank_fig(h=3.8); gs = grid(fig, 1, 2, wspace=0.12)
for i, ((y0, y1), t) in enumerate(steps.items()):
    ax = fig.add_subplot(gs[i])
    waterfall(ax, ["Active\ncustomers", "Orders per\ncustomer", "Order\nvalue", "Margin"], (t.effect / LAKH).tolist(),
              start_label=f"{y0}", start=gp_y[y0] / LAKH, end_label=f"{y1}",
              fmt=lambda v: f"{v:+.1f}", total_fmt=lambda v: f"₹{v:.1f} L",
              err=[None if np.isnan(lo) else (lo / LAKH, hi / LAKH) for lo, hi in zip(t.lo, t.hi)], ylim=(0, 125))
    ax.set_title(f"{y0} → {y1}: {gp_y[y1] / gp_y[y0] - 1:+.0%}", loc="left", fontsize=10)
s1, s2 = steps[(2023, 2024)], steps[(2024, 2025)]
headline(fig, f"2024's drop came from {int(dv['Active customers'][2023] - dv['Active customers'][2024])} fewer active customers "
              f"({s1.effect['Active customers'] / LAKH:+.1f} L) and a thinner margin ({s1.effect['Margin'] / LAKH:+.1f} L); "
              f"2025's recovery is {int(dv['Active customers'][2025] - dv['Active customers'][2024])} more customers, the rest is within noise",
         "Jan-Oct gross profit, ₹ L, split exactly into four drivers (LMDI); whiskers: 95% bootstrap intervals")
footnote(fig, f"{SRC} Active customers {dv['Active customers'].astype(int).tolist()}, margin {[f'{m:.1%}' for m in dv['Margin']]}. "
              "Active customers is a count of everyone (no whisker); bars whose whisker crosses zero are within noise. Decision: page 3 keeps the four-driver table; growth needs customers.")
save(fig, "ds/q7_driver_decomposition")

# %% [markdown]
# ## B. Bridge 2024 → 2025 (Jan-Oct): volume, category mix, discount, product mix
# Gross profit per category = units × profit per unit. **Volume**: change in units at 2024 average profit per unit.
# **Category mix**: change in category shares at 2024 category profit per unit. **Discount**: what 2025 sales would have
# kept at 2024's effective discount rate per category. **Product mix**: the rest of the per-unit change (which products sold
# within a category; list prices never change in this data, so there is no price effect). The parts add up exactly.
# %%
CATS = sorted(R.category.unique())


def oc_tot(d):
    """Order x category totals: array (orders, categories, [units, gp, gross, net])."""
    g = d.groupby(["order_id", "category"])[["quantity", "gross_profit", "gross_amount", "net_sales"]].sum()
    return g.unstack("category").reindex(columns=pd.MultiIndex.from_product([g.columns, CATS])).fillna(0).to_numpy().reshape(-1, 4, len(CATS)).transpose(0, 2, 1)


def bridge(a0, a1):
    """a0, a1: (categories, [units, gp, gross, net]) totals for the two years."""
    u0, gp0, gr0, n0 = a0.T; u1, gp1, gr1, n1 = a1.T
    U0, U1 = u0.sum(), u1.sum()
    g0, g1, gbar0 = gp0 / u0, gp1 / u1, gp0.sum() / U0
    vol = (U1 - U0) * gbar0
    mix = U1 * ((u1 / U1 - u0 / U0) * (g0 - gbar0)).sum()
    rate = (u1 * (g1 - g0)).sum()
    disc = -(gr1 * ((1 - n1 / gr1) - (1 - n0 / gr0))).sum()
    return {"Volume": vol, "Category mix": mix, "Discount": disc, "Product mix": rate - disc}


A24, A25 = oc_tot(Y[2024]), oc_tot(Y[2025])
br = bridge(A24.sum(axis=0), A25.sum(axis=0))
assert abs(sum(br.values()) - (gp_y[2025] - gp_y[2024])) < 1
bb = pd.DataFrame([bridge(pick(A24).sum(axis=0), pick(A25).sum(axis=0)) for _ in range(B)])
bt = pd.DataFrame({"effect": br, "lo": bb.quantile(0.025), "hi": bb.quantile(0.975)})
units = R.groupby("year").quantity.sum(); disc_rate = 1 - R.groupby("year").net_sales.sum() / R.groupby("year").gross_amount.sum()
display((bt / LAKH).round(1)); print("units", units.to_dict(), "| discount rate", disc_rate.round(4).to_dict())
fig, ax = new_fig(h=3.8)
waterfall(ax, list(bt.index), (bt.effect / LAKH).tolist(), start_label="2024", start=gp_y[2024] / LAKH, end_label="2025",
          fmt=lambda v: f"{v:+.1f}", total_fmt=lambda v: f"₹{v:.1f} L", err=[(lo / LAKH, hi / LAKH) for lo, hi in zip(bt.lo, bt.hi)],
          ylim=(0, 110))
big = bt.effect.abs().idxmax()
headline(fig, f"2025's +₹{(gp_y[2025] - gp_y[2024]) / LAKH:.1f} L is mostly {big.lower()} ({bt.effect[big] / LAKH:+.1f} L); "
              f"every bar's 95% interval crosses zero, so no single driver is proven",
         "Jan-Oct gross profit 2024 → 2025, ₹ L; whiskers: 95% bootstrap intervals (resampling orders)")
footnote(fig, f"{SRC} Units {int(units[2024])} → {int(units[2025])}; effective discount {disc_rate[2024]:.1%} → {disc_rate[2025]:.1%}. "
              "Prices never change, so there is no price bar. Decision: the README states the recovery as small and unexplained.")
save(fig, "ds/q8_bridge_2024_2025")

# %% [markdown]
# ## C. Cancellations: what are they associated with?
# Order level, all years. With 8 drivers and about 20 levels, about one level would flag at p < 0.05 by chance alone.
# %%
Oa = O.copy()
Oa["cancelled"] = Oa.order_status.eq("Cancelled")
Oa = Oa.merge(C[["customer_id", "segment"]], on="customer_id", how="left")
Oa["order discount"] = pd.Categorical(Oa.discount_percent.map(lambda v: f"{v}%"), ["0%", "5%", "10%", "15%"], ordered=True)
Oa["lines in order"] = pd.cut(Oa.lines, [0, 2, 4, 20], labels=["1-2", "3-4", "5+"]).astype(str)
Oa["year"] = Oa.year.astype(str)
k_all, n_all = int(Oa.cancelled.sum()), len(Oa)
rows = []
for drv in ["payment_method", "order discount", "segment", "lines in order", "year"]:
    t = Oa.groupby(drv, observed=True).cancelled.agg(["sum", "count"])
    p = stats.chi2_contingency(np.c_[t["sum"], t["count"] - t["sum"]])[1] if (t["sum"] > 0).sum() > 1 else 1.0
    for lev, r in t.iterrows():
        lo, hi = wilson(r["sum"], r["count"])
        rows.append((drv.replace("_", " "), str(lev), r["sum"] / r["count"], lo, hi, int(r["count"]), p))
cx = pd.DataFrame(rows, columns=["driver", "level", "rate", "lo", "hi", "n", "p"])
display(cx.round(3))
fig, ax = new_fig(h=5.0, left=0.27)
yy = np.arange(len(cx))[::-1]
ax.errorbar(cx.rate, yy, xerr=[cx.rate - cx.lo, cx.hi - cx.rate], fmt="o", color=BRAND, ecolor=MIDBRAND, elinewidth=2.5, ms=6)
ax.axvline(k_all / n_all, color=ACCENT, ls="--", lw=1)
ax.set_yticks(yy, [f"{d}: {l} (n={n})" for d, l, n in zip(cx.driver, cx.level, cx.n)], fontsize=8)
for d, g in cx.groupby("driver", sort=False):
    ax.text(0.40, yy[g.index[0]], f"p = {g.p.iloc[0]:.2f}", fontsize=8, color=MUTED, va="center")
ax.set_xlim(0, 0.45); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); clean_axes(ax, grid="x")
n_drv = cx.driver.nunique(); bonf = 0.05 / n_drv
top = cx[cx.p == cx.p.min()].sort_values("rate").iloc[[0, -1]]
headline(fig, f"Orders with a {top.level.iloc[-1]} order discount cancel more often ({top.rate.iloc[-1]:.0%} vs {top.rate.iloc[0]:.0%} "
              f"at {top.level.iloc[0]}, p = {cx.p.min():.2f}), but with {n_drv} drivers tested that is not past the corrected bar of p < {bonf:.2f}",
         "Cancelled share of orders by driver level, Wilson 95% intervals; dashed line: overall rate")
footnote(fig, f"Source: Online Sales Data, all {n_all} orders, {k_all} cancelled. Chi-square test per driver. "
              f"Bonferroni threshold 0.05 / {n_drv} = {bonf:.2f}. Decision: treat it as a hypothesis; the discount-cap rollout (06c) tracks "
              "cancellations as a guardrail metric. Returns (6 lines) are too few to analyse.")
save(fig, "ds/q9_cancellation_drivers")
