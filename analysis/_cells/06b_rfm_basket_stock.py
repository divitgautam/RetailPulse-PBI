# %% [markdown]
# ## D. Is profit concentrated in a few customers? Gini against a fair null
# A random baseline must keep the data's structure: every active customer has at least one revenue order. The null gives
# each customer one of the real orders first, then deals the remaining orders out at random (order profits unchanged).
# A plain shuffle would leave some customers empty and overstate concentration. RFM segments (notebook 02, q26) only
# mean something if the observed curve sits outside this band.
# %%
RA = L[L.is_revenue]                                                   # all revenue orders, all months
ordp = RA.groupby(["order_id", "customer_id"]).gross_profit.sum().reset_index()
custs = ordp.customer_id.unique()
gp_c = ordp.groupby("customer_id").gross_profit.sum().to_numpy()


def gini(v):
    v = np.sort(np.asarray(v, float)); n = len(v)
    return (2 * np.arange(1, n + 1) - n - 1).dot(v) / (n * v.sum())


def fair_null(rng):
    o = ordp.sample(frac=1, random_state=int(rng.integers(1e9))).reset_index(drop=True)
    owner = np.empty(len(o), int)
    owner[:len(custs)] = np.arange(len(custs))                         # one order per customer first
    owner[len(custs):] = rng.integers(0, len(custs), len(o) - len(custs))
    return np.bincount(owner, weights=o.gross_profit.to_numpy(), minlength=len(custs)), np.bincount(owner, minlength=len(custs))


def lorenz(v):
    v = np.sort(v)[::-1]; return np.r_[0, np.cumsum(v) / v.sum()]


g_obs = gini(gp_c)
g_ci = boot_ci(gp_c, gini, n=1000)
sims = [fair_null(rng) for _ in range(1000)]
g_null = np.array([gini(s[0]) for s in sims])
curves = np.array([lorenz(s[0]) for s in sims])
x = np.linspace(0, 1, len(custs) + 1)
top20 = lorenz(gp_c)[int(0.2 * len(custs))]
null_top20 = np.percentile(curves[:, int(0.2 * len(custs))], [2.5, 97.5])
p_null = (g_null >= g_obs).mean()
oc_obs = ordp.groupby("customer_id").size().value_counts().sort_index()
print(f"Gini {g_obs:.3f} (95% CI {g_ci[0]:.3f}-{g_ci[1]:.3f}) | fair null {g_null.mean():.3f} ({np.percentile(g_null, 2.5):.3f}-{np.percentile(g_null, 97.5):.3f}) "
      f"| share of nulls >= observed {p_null:.2f} | top 20% hold {top20:.0%} (null {null_top20[0]:.0%}-{null_top20[1]:.0%})")
fig = blank_fig(h=3.8); gs = grid(fig, 1, 2, wspace=0.25)
a1, a2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
a1.fill_between(x, np.percentile(curves, 2.5, axis=0), np.percentile(curves, 97.5, axis=0), color=LTGREY, label="fair random null (95%)")
a1.plot(x, lorenz(gp_c), color=BRAND, lw=2, label="observed")
a1.plot([0, 1], [0, 1], color=GREY, lw=0.8, ls=":")
a1.axvline(0.2, color=GREY, lw=0.8, ls=":"); note(a1, 0.22, 0.12, f"top 20% hold {top20:.0%}")
a1.set_xlabel("share of customers (highest profit first)"); a1.set_ylabel("share of gross profit")
a1.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}")); a1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
a1.legend(frameon=False, fontsize=8.5, loc="lower right"); a1.set_title("Lorenz curve of profit per customer", loc="left", fontsize=10); clean_axes(a1, grid="both")
null_oc = np.mean([np.bincount(s[1], minlength=8)[1:8] for s in sims], axis=0)
ks = np.arange(1, 8)
a2.bar(ks - 0.2, oc_obs.reindex(ks, fill_value=0).values, width=0.4, color=BRAND, label="observed")
a2.bar(ks + 0.2, null_oc, width=0.4, color=GREY, label="fair null (mean)")
a2.set_xticks(ks); a2.set_xlabel("revenue orders per customer"); a2.legend(frameon=False, fontsize=8.5)
a2.set_title("Customers by number of orders", loc="left", fontsize=10); clean_axes(a2)
inside = np.percentile(g_null, 2.5) <= g_obs <= np.percentile(g_null, 97.5)
headline(fig, f"Profit is no more concentrated than chance: Gini {g_obs:.2f} vs {g_null.mean():.2f} when orders are dealt to customers "
              f"at random; the top 20% hold {top20:.0%} (random: {null_top20[0]:.0%} to {null_top20[1]:.0%})" if inside else
              f"Profit is more concentrated than chance: Gini {g_obs:.2f} vs {g_null.mean():.2f} under a fair random null; the top 20% hold {top20:.0%}",
         "Left: observed Lorenz curve and the fair-null band. Right: orders per customer, observed vs the null's average")
footnote(fig, f"Source: Online Sales Data, {len(ordp)} revenue orders from {len(custs)} active customers. Null: every customer keeps one order, the rest "
              "go to random customers (1,000 runs). Decision: RFM tiers describe history but carry no loyalty signal beyond chance; "
              "CRM targets one-time buyers by recency, not by tier.")
save(fig, "ds/q10_concentration_null")

# %% [markdown]
# ## E. Stock vs sales: considered and rejected
# `stock_quantity` is a single snapshot with no date. If it were a real stock level, it should relate to what sells.
# %%
last12 = L[L.is_revenue & (L.order_date >= "2024-11-01")]
units12 = last12.groupby("product_id").quantity.sum().reindex(P.product_id).fillna(0).to_numpy()
stock = P.stock_quantity.to_numpy()
cover = np.where(units12 > 0, stock / (units12 / 12), np.nan)
rho_s = stats.spearmanr(stock, units12)
value_cr = (P.stock_quantity * P.cost_price).sum() / 1e7
gp12_cr = last12.gross_profit.sum() / 1e7
print(f"median cover {np.nanmedian(cover) / 12:.0f} years; rho(stock, units) {rho_s.statistic:+.2f} (p {rho_s.pvalue:.2f}); "
      f"stock at cost ₹{value_cr:.0f} Cr vs 12-month gross profit ₹{gp12_cr:.2f} Cr; products with no sales {int((units12 == 0).sum())}")
fig, ax = new_fig(h=3.6)
jit = units12 + rng.uniform(-0.25, 0.25, len(units12))
ax.scatter(jit, stock, s=18, color=BRAND, alpha=0.6, edgecolor="none")
ax.set_xlabel("units sold in the last 12 months (Nov 2024 to Oct 2025)"); ax.set_ylabel("stock on hand (units)")
ax.set_ylim(0, stock.max() * 1.08); clean_axes(ax, grid="both")
note(ax, units12.max() * 0.55, stock.max() * 0.95, f"Spearman rho = {rho_s.statistic:+.2f}")
headline(fig, f"Stock does not track sales: the median product holds {np.nanmedian(cover) / 12:.0f} years of demand and stock is unrelated "
              f"to units sold (rho {rho_s.statistic:+.2f})",
         "One dot per product (200); horizontal jitter separates equal unit counts")
footnote(fig, f"Source: Online Sales Data, Products sheet (stock_quantity, no snapshot date) and revenue lines. Stock at cost would be "
              f"₹{value_cr:.0f} Cr against ₹{gp12_cr:.2f} Cr of yearly gross profit. Decision: no inventory analysis or reorder advice; "
              "the field needs a dated, verified stock extract first (audit q15).")
save(fig, "ds/q11_stock_vs_sales")
