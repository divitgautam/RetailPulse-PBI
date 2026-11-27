# %% [markdown]
# # 05 · Data science review: how sure are the dashboard's claims?
#
# One chart per headline claim on the report: the method, the result with a 95% interval, and what it changes.
# Intervals: Wilson for proportions, bootstrap over **customers** (or orders) for ratios, because rows repeat within them.
# The data look synthetic (section F), so every association below is a hypothesis to test, not a cause.
# Charts are written to `docs/ds/`; the written review is `docs/data_science_review.md`.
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
R = L[L.is_revenue].copy()
R["year"] = R.order_date.dt.year
buyers = C[C.lifetime_orders > 0].copy()
buyers["recurring"] = buyers.lifetime_orders >= 2
assert len(buyers) == 220 and buyers.recurring.sum() == 116          # reconciled (docs/reconciliation.md)
SRC = "Source: Online Sales Data, Jan 2023 to Oct 2025 (1,500 lines, 405 orders, 220 buyers)."
B = 2000
rng = np.random.default_rng(7)


def boot_customers(df, stat, n=B, key="customer_id"):
    """Bootstrap a statistic by resampling customers (all their rows together)."""
    ids = df[key].unique()
    groups = {k: g for k, g in df.groupby(key)}
    out = []
    for _ in range(n):
        pick = rng.choice(ids, len(ids))
        out.append(stat(pd.concat([groups[k] for k in pick], ignore_index=True)))
    return np.percentile(out, [2.5, 97.5])

# %% [markdown]
# ## A. Repeat rate: 52.7%, and Retail (54%) vs Wholesale (49%)
# %%
k, n = int(buyers.recurring.sum()), len(buyers)
rows = [("All buyers", k, n)] + [(s, int(g.recurring.sum()), len(g)) for s, g in buyers.groupby("segment")]
rr = pd.DataFrame(rows, columns=["group", "k", "n"])
rr["p"] = rr.k / rr.n
rr[["lo", "hi"]] = np.array([wilson(a, b) for a, b in zip(rr.k, rr.n)])
ret, whs = rr.set_index("group").loc["Retail"], rr.set_index("group").loc["Wholesale"]
diff = ret.p - whs.p
se = np.sqrt(ret.p * (1 - ret.p) / ret.n + whs.p * (1 - whs.p) / whs.n)
chi = stats.chi2_contingency([[ret.k, ret.n - ret.k], [whs.k, whs.n - whs.k]])[1]
display(rr.round(3))
fig, ax = new_fig(h=3.2)
y = np.arange(len(rr))[::-1]
ax.errorbar(rr.p, y, xerr=[rr.p - rr.lo, rr.hi - rr.p], fmt="o", color=BRAND, ecolor=MIDBRAND, elinewidth=3, capsize=0, ms=8)
for yi, r in zip(y, rr.itertuples()):
    ax.text(r.hi + 0.01, yi, f"{r.p:.0%}  ({r.lo:.0%} to {r.hi:.0%}, n = {r.n})", va="center", fontsize=9, color=INK)
ax.set_yticks(y, rr.group); ax.set_xlim(0.3, 0.85); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.axvline(rr.p.iloc[0], color=GREY, lw=1, ls=":"); clean_axes(ax, grid="x")
headline(fig, f"About half of buyers come back ({rr.p.iloc[0]:.0%}, 95% CI {rr.lo.iloc[0]:.0%} to {rr.hi.iloc[0]:.0%}); "
              f"Retail and Wholesale show no detectable gap ({diff * 100:+.0f} pp, CI {(diff - 1.96 * se) * 100:+.0f} to {(diff + 1.96 * se) * 100:+.0f} pp)",
         "Share of buyers with 2+ orders, with Wilson 95% intervals")
footnote(fig, f"{SRC} Chi-square p = {chi:.2f}. With {int(whs.n)} Wholesale buyers only a gap of about {2.8 * se * 100:.0f} pp or more could be detected (80% power). "
              "Decision: the page 1 segment chart is descriptive; the README and review state the gap is not significant.")
save(fig, "ds/q1_repeat_rate")
print(f"diff {diff:+.3f}, 95% CI {diff - 1.96 * se:+.3f} to {diff + 1.96 * se:+.3f}, p = {chi:.2f}")

# %% [markdown]
# ## B. "Recurring buyers earn 2.8x": how much of that is just more orders?
# The multiplier is per active buyer. A recurring buyer has 2+ orders by definition, so part of the gap is mechanical.
# The fair comparison is profit **per order**.
# %%
act = R.groupby("customer_id").agg(gp=("gross_profit", "sum"), orders=("order_id", "nunique")).reset_index()
act = act.merge(buyers[["customer_id", "recurring"]], on="customer_id")
def mult(d):
    a, b = d[d.recurring], d[~d.recurring]
    return a.gp.mean() / b.gp.mean()
def per_order(d):
    a, b = d[d.recurring], d[~d.recurring]
    return (a.gp.sum() / a.orders.sum()) / (b.gp.sum() / b.orders.sum())
m, m_ci = mult(act), boot_customers(act, mult)
po, po_ci = per_order(act), boot_customers(act, per_order)
gp_rec_o = act[act.recurring].gp.sum() / act[act.recurring].orders.sum()
gp_one_o = act[~act.recurring].gp.sum() / act[~act.recurring].orders.sum()
print(f"per buyer {m:.2f}x (CI {m_ci[0]:.2f}-{m_ci[1]:.2f}); per order {po:.2f}x (CI {po_ci[0]:.2f}-{po_ci[1]:.2f}); orders per recurring buyer {act[act.recurring].orders.mean():.2f}")
fig, ax = new_fig(h=3.0, left=0.2)
lab = ["Profit per active buyer", "Profit per order"]
vals, cis = [m, po], [m_ci, po_ci]
yy = [1, 0]
ax.errorbar(vals, yy, xerr=[[v - c[0] for v, c in zip(vals, cis)], [c[1] - v for v, c in zip(vals, cis)]], fmt="o", color=BRAND,
            ecolor=MIDBRAND, elinewidth=3, ms=9)
for v, c, yi in zip(vals, cis, yy):
    ax.text(c[1] + 0.06, yi, f"{v:.2f}x  (95% CI {c[0]:.2f} to {c[1]:.2f})", va="center", fontsize=9.5)
ax.axvline(1, color=GREY, lw=1, ls=":"); note(ax, 1.02, 0.5, "1x = no difference")
ax.set_yticks(yy, lab); ax.set_xlim(0.5, 4.2); clean_axes(ax, grid="x")
headline(fig, f"Recurring buyers are worth {m:.1f}x per buyer but only {po:.1f}x per order: the gap is order count, not bigger orders",
         "Recurring ÷ one-time gross profit, ratio with 95% bootstrap interval (2,000 resamples of customers)")
footnote(fig, f"{SRC} Per order: ₹{gp_rec_o / 1e5:.2f} L vs ₹{gp_one_o / 1e5:.2f} L. Decision: the lever is a second order "
              "(frequency), not upselling recurring buyers; the dashboard's 2.8x card keeps its per-buyer wording.")
save(fig, "ds/q2_recurring_multiplier")

# %% [markdown]
# ## C. PPAC 2025 vs 2024 (Jan to Oct): is -1.3% a decline?
# %%
lfl = R[R.order_date.dt.month <= 10]
def ppac_ratio(d):
    a, b = d[d.year == 2025], d[d.year == 2024]
    return (a.gross_profit.sum() / a.customer_id.nunique()) / (b.gross_profit.sum() / b.customer_id.nunique()) - 1
two = lfl[lfl.year.isin([2024, 2025])]
pr = ppac_ratio(two)
pr_ci = boot_customers(two, ppac_ratio)
tgt = 0.05
print(f"PPAC change {pr:+.1%} (95% CI {pr_ci[0]:+.1%} to {pr_ci[1]:+.1%})")
fig, ax = new_fig(h=2.6)
ax.errorbar([pr], [0], xerr=[[pr - pr_ci[0]], [pr_ci[1] - pr]], fmt="o", color=BRAND, ecolor=MIDBRAND, elinewidth=4, ms=10)
ax.axvline(0, color=GREY, lw=1, ls=":"); ax.axvline(tgt, color=ACCENT, lw=1.5, ls="--")
note(ax, tgt + 0.01, 0.25, "target +5%"); note(ax, pr, 0.22, f"{pr:+.1%}")
ax.set_yticks([]); ax.set_ylim(-0.6, 0.6); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:+.0%}"))
ax.set_xlim(min(pr_ci[0], -0.3) - 0.05, max(pr_ci[1], 0.3) + 0.1); clean_axes(ax, grid="x")
headline(fig, f"PPAC's {pr:+.1%} change is noise: the 95% interval runs from {pr_ci[0]:+.0%} to {pr_ci[1]:+.0%}, and the +5% target sits inside it too",
         "Profit per active customer, Jan-Oct 2025 vs Jan-Oct 2024, bootstrap over customers")
footnote(fig, f"{SRC} {two[two.year == 2024].customer_id.nunique()} and {two[two.year == 2025].customer_id.nunique()} active customers. "
              "Decision: the review and README give PPAC with its interval; with ~90 customers a year a ±5% target cannot be judged in one year.")
save(fig, "ds/q3_ppac_change")

# %% [markdown]
# ## D. Margin falls with item discount (30% → 17%): arithmetic or behaviour?
# Cost does not change with the discount, so margin falls by construction. The business question is whether discounts
# **buy volume**: do discounted lines sell more units?
# %%
R["disc"] = R.item_discount_percent
q = R.groupby("disc").agg(lines=("order_item_id", "count"), units=("quantity", "mean"), net=("net_sales", "sum"), gp=("gross_profit", "sum"))
q["margin"] = q.gp / q.net
q["mean_units_ci"] = [boot_ci(R.loc[R.disc == d, "quantity"].values) for d in q.index]
# arithmetic check: margin if every line kept its own price and cost and only the discount changed
list_margin = 1 - (R.cost_price * R.quantity).sum() / (R.gross_amount * (1 - R.discount_percent / 100)).sum()
q["arith_margin"] = [1 - (1 - list_margin) / (1 - d / 100) for d in q.index]
kw = stats.kruskal(*[R.loc[R.disc == d, "quantity"] for d in q.index])
rho = stats.spearmanr(R.disc, R.quantity)
display(q.drop(columns="mean_units_ci").round(3))
fig = blank_fig(h=3.6); gs = grid(fig, 1, 2, wspace=0.3)
a1, a2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
xs = np.arange(len(q))
a1.bar(xs, q.margin, color=BRAND, width=0.6, label="actual")
a1.plot(xs, q.arith_margin, "o--", color=ACCENT, label="arithmetic only")
for xi, v in zip(xs, q.margin): a1.text(xi, v / 2, f"{v:.1%}", ha="center", fontsize=9, color="white", fontweight="bold")
a1.set_xticks(xs, [f"{d}%" for d in q.index]); a1.set_ylim(0, 0.38); a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
a1.set_title("Gross margin by item discount", loc="left", fontsize=10); a1.legend(frameon=False, fontsize=8.5); clean_axes(a1)
lo = [m_ - c[0] for m_, c in zip(q.units, q.mean_units_ci)]; hi = [c[1] - m_ for m_, c in zip(q.units, q.mean_units_ci)]
a2.errorbar(xs, q.units, yerr=[lo, hi], fmt="o", color=BRAND, ecolor=MIDBRAND, elinewidth=3, ms=8)
a2.set_xticks(xs, [f"{d}%" for d in q.index]); a2.set_ylim(0, 2.0)
a2.set_title("Units per line (95% CI)", loc="left", fontsize=10); clean_axes(a2)
headline(fig, f"Discounts cut margin by arithmetic and buy no extra units: {q.units.iloc[0]:.1f} units per line at 0% vs {q.units.iloc[-1]:.1f} at 15% "
              f"(Kruskal p = {kw.pvalue:.2f})",
         "Left: actual margin vs the margin the discount alone would give. Right: mean quantity per order line by item discount")
footnote(fig, f"{SRC} Revenue lines only. Spearman rho(discount, units) = {rho.statistic:+.2f}. Observational: discounts were not assigned at random. "
              "Decision: the 10% discount cap is sized in 06c; too few orders for an A/B test, so it becomes a monitored rollout.")
save(fig, "ds/q4_discount_volume")

# %% [markdown]
# ## E. Category margins (25.3% to 27.3%): real differences?
# %%
cm = []
for cat_, g in R.groupby("category"):
    ci = boot_customers(g, lambda d: d.gross_profit.sum() / d.net_sales.sum(), n=1000, key="order_id")
    cm.append((cat_, g.gross_profit.sum() / g.net_sales.sum(), *ci, g.order_id.nunique()))
cm = pd.DataFrame(cm, columns=["category", "margin", "lo", "hi", "orders"]).sort_values("margin")
p_cat = stats.kruskal(*[g.gross_profit / g.net_sales for _, g in R.groupby("category")]).pvalue
display(cm.round(3))
fig, ax = new_fig(h=3.4, left=0.16)
yy = np.arange(len(cm))
ax.errorbar(cm.margin, yy, xerr=[cm.margin - cm.lo, cm.hi - cm.margin], fmt="o", color=BRAND, ecolor=MIDBRAND, elinewidth=3, ms=8)
for yi, r in zip(yy, cm.itertuples()):
    ax.text(r.hi + 0.003, yi, f"{r.margin:.1%} ({r.lo:.1%} to {r.hi:.1%})", va="center", fontsize=9)
ax.set_yticks(yy, cm.category); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.set_xlim(cm.lo.min() - 0.01, cm.hi.max() + 0.045); clean_axes(ax, grid="x")
spread = (cm.margin.max() - cm.margin.min()) * 100
headline(fig, f"Category margins sit within {spread:.1f} points ({cm.category.iloc[0]} {cm.margin.iloc[0]:.1%} to {cm.category.iloc[-1]} "
              f"{cm.margin.iloc[-1]:.1%}) and every 95% interval overlaps: a small gap, not a pricing problem",
         "Gross margin by category with 95% bootstrap intervals (resampling orders)")
footnote(fig, f"{SRC} Line-level margins differ across the 5 categories (Kruskal p = {p_cat:.2f}), but the category totals' intervals overlap. Decision: category ranking on page 2 is "
              "descriptive; pricing action should target discounts (D), not categories.")
save(fig, "ds/q5_category_margin")

# %% [markdown]
# ## F. Is the data synthetic? Diagnostics
# %%
wd = O.order_date.dt.dayofweek.value_counts().sort_index()
p_wd = stats.chisquare(wd).pvalue
qty = R.quantity.value_counts().sort_index()
p_q = stats.chisquare(qty).pvalue
num = R[["quantity", "unit_price", "item_discount_percent", "discount_percent", "tax_percent"]].corr(method="spearman")
max_r = num.where(~np.eye(len(num), dtype=bool)).abs().max().max()
print(f"weekday chi2 p = {p_wd:.2f}; quantity uniform 1-5 chi2 p = {p_q:.2f}; max |rho| among numeric fields {max_r:.2f}")
fig = blank_fig(h=3.2); gs = grid(fig, 1, 2, wspace=0.3)
a1, a2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
a1.bar(range(7), wd.values, color=BRAND, width=0.6); a1.axhline(wd.mean(), color=ACCENT, ls="--", lw=1)
a1.set_xticks(range(7), ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]); a1.set_title(f"Orders by weekday (uniform p = {p_wd:.2f})", loc="left", fontsize=10); clean_axes(a1)
a2.bar(qty.index, qty.values, color=BRAND, width=0.6)
share1 = qty.iloc[0] / qty.sum()
a2.set_title(f"Lines by quantity ({share1:.0%} are single units)", loc="left", fontsize=10); clean_axes(a2)
headline(fig, f"The data look generated: orders spread evenly over weekdays (p = {p_wd:.2f}) and price, quantity, discount and tax "
              f"are unrelated (no |rho| above {max_r:.2f})",
         "Dashed line: orders per weekday if every day were equally likely")
footnote(fig, f"{SRC} Real retail shows weekly cycles and skewed basket sizes. Decision: every finding is framed as a hypothesis "
              "and every recommendation as a test; nulls are expected and reported.")
save(fig, "ds/q6_synthetic_check")

# %% [markdown]
# ## Summary table (feeds `docs/data_science_review.md`)
# %%
summary = pd.DataFrame([
    ("Repeat rate", f"{rr.p.iloc[0]:.1%}", f"{rr.lo.iloc[0]:.1%} to {rr.hi.iloc[0]:.1%}", "Wilson"),
    ("Retail - Wholesale repeat rate", f"{diff * 100:+.1f} pp", f"{(diff - 1.96 * se) * 100:+.1f} to {(diff + 1.96 * se) * 100:+.1f} pp", f"chi-square p = {chi:.2f}"),
    ("Recurring/one-time profit per buyer", f"{m:.2f}x", f"{m_ci[0]:.2f} to {m_ci[1]:.2f}", "bootstrap customers"),
    ("Recurring/one-time profit per order", f"{po:.2f}x", f"{po_ci[0]:.2f} to {po_ci[1]:.2f}", "bootstrap customers"),
    ("PPAC 2025 vs 2024 (Jan-Oct)", f"{pr:+.1%}", f"{pr_ci[0]:+.1%} to {pr_ci[1]:+.1%}", "bootstrap customers"),
    ("Units per line, 0% vs 15% item discount", f"{q.units.iloc[0]:.2f} vs {q.units.iloc[-1]:.2f}", f"Kruskal p = {kw.pvalue:.2f}", "Kruskal-Wallis"),
    ("Category margin spread", f"{(cm.margin.max() - cm.margin.min()) * 100:.1f} pp", f"Kruskal p = {p_cat:.2f}", "bootstrap orders"),
    ("Synthetic-data diagnostics", f"weekday p = {p_wd:.2f}; {share1:.0%} single-unit lines", f"max |rho| = {max_r:.2f}", "chi-square, Spearman"),
], columns=["claim", "estimate", "95% CI / test", "method"])
summary.to_csv(ROOT / "analysis" / "output" / "data_science_summary.csv", index=False)
display(summary)
