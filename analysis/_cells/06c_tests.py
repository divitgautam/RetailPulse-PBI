# %% [markdown]
# ## F. Recommendations as tests: unit, metric, baseline, MDE, per-arm sample size
# Each lever on the dashboard's forecast page is sized as a randomised test. Baselines come from the last 12 full months
# (Nov 2024 to Oct 2025). Power 80%, two-sided alpha 5%. Where the available population is too small, the table says
# the smallest effect it could detect, and the lever gets a different design (monitored rollout or learning pilot).
# %%
O12 = O[O.is_revenue & (O.order_date >= "2024-11-01")]
mu, sd = O12.gross_profit.mean(), O12.gross_profit.std()
orders_pm = len(O12) / 12
one_time_now = int((C.lifetime_orders == 1).sum())
never = int((C.lifetime_orders == 0).sum())


def mde_prop(p0, n_arm):
    """Smallest absolute lift detectable with n_arm per arm (0.5 pp steps)."""
    for d in np.arange(0.005, 1 - p0, 0.005):
        if n_prop(p0, d) <= n_arm:
            return d
    return np.nan


tests = []
# 1. Discount cap: randomise orders (checkout), metric gross profit per order
d1 = 0.10 * mu
n1 = n_mean(sd, d1)
n1_6m = int(orders_pm * 6 / 2)
mde1_6m = 2.8 * sd * np.sqrt(2 / n1_6m) / mu
tests.append(dict(test="Cap item discounts at 10%, no stacking", unit="order (checkout)", metric="gross profit per order",
                  baseline=f"₹{mu:,.0f} (sd ₹{sd:,.0f})", mde="+10% (₹{:,.0f})".format(d1), n_arm=n1, available=f"{orders_pm:.0f} orders / month",
                  run=f"{2 * n1 / orders_pm:.0f} months (~{2 * n1 / orders_pm / 12:.0f} years); 6 months detects +{mde1_6m:.0%}",
                  guardrail="cancellation rate, orders per customer"))
# 2. Second-order nudge: one-time buyers, metric second order within 180 days (KM baseline 20%, notebook 02 q23)
p2 = 0.20
n2 = n_prop(p2, 0.10)
mde2 = mde_prop(p2, one_time_now // 2)
tests.append(dict(test="Second-order nudge to one-time buyers", unit="one-time buyer", metric="2nd order within 180 days",
                  baseline=f"{p2:.0%} (Kaplan-Meier)", mde="+10 pp", n_arm=n2, available=f"{one_time_now} one-time buyers now",
                  run=f"not powered: {one_time_now // 2}/arm detects +{mde2 * 100:.1f} pp", guardrail="unsubscribe rate, discount cost"))
# 3. First-order offer to never-ordered customers (illustrative baseline 5%)
p3 = 0.05
n3 = n_prop(p3, 0.10)
mde3 = mde_prop(p3, never // 2)
tests.append(dict(test="First-order offer to never-ordered customers", unit="registered customer", metric="first order within 90 days",
                  baseline=f"{p3:.0%} (assumed)", mde="+10 pp", n_arm=n3, available=f"{never} never-ordered",
                  run=f"{never // 2}/arm detects +{mde3 * 100:.1f} pp", guardrail="profit per first order"))
TT = pd.DataFrame(tests)
TT.to_csv(ROOT / "analysis" / "output" / "test_designs.csv", index=False)
display(TT)

fig, ax = new_fig(h=3.2, left=0.3)
avail = [orders_pm * 6 / 2, one_time_now / 2, never / 2]                # per arm: 6 months of orders split in two; whole populations
yy = np.arange(len(TT))[::-1]
ax.barh(yy + 0.18, TT.n_arm, height=0.34, color=BRAND, label="needed per arm")
ax.barh(yy - 0.18, avail, height=0.34, color=GREY, label="available per arm")
for yi, need, av in zip(yy, TT.n_arm, avail):
    ax.text(need + 5, yi + 0.18, f"{need:,}", va="center", fontsize=9)
    ax.text(av + 5, yi - 0.18, f"{av:,.0f}", va="center", fontsize=9, color=MUTED)
ax.set_yticks(yy, TT.test, fontsize=9); ax.legend(frameon=False, fontsize=8.5, loc="lower right"); clean_axes(ax, grid="x")
headline(fig, f"No lever can be A/B-tested here: the discount cap needs {n1:,} orders per arm (about {2 * n1 / orders_pm / 12:.0f} years); "
              f"CRM tests reach {min(a / n for a, n in zip(avail[1:], TT.n_arm[1:])):.0%} to {max(a / n for a, n in zip(avail[1:], TT.n_arm[1:])):.0%} of their sample",
         "Per-arm sample size for 80% power at alpha 0.05 vs the population available (discount cap: six months of orders)")
footnote(fig, f"Baselines: last 12 months. Discount cap: mean gross profit per order ₹{mu:,.0f}, sd ₹{sd:,.0f}, MDE 10%. Nudge: 20% second-order rate "
              f"at 180 days; with {one_time_now // 2} per arm only +{mde2 * 100:.0f} pp is detectable. Offer: 5% baseline is assumed. "
              f"Six months of orders detects only +{mde1_6m:.0%}. Decision: roll the cap out with a pre-registered stop rule (monthly orders and "
              "cancellations vs the last 12 months); run the CRM ideas as learning pilots with their limits stated.")
save(fig, "ds/q12_test_sizing")
