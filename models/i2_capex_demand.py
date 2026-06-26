#!/usr/bin/env python3
"""Indicator 2 — capex-vs-demand gap.
The assumption-free finding: hyperscaler AI capex is growing far faster than the
cloud/AI revenue it is built to serve. Plus a labeled ROIC break-even (explicit
assumptions) and the honest non-uniformity (AWS-scale revenue can clear it; the
smaller-cloud builders cannot). Renders the growth-divergence figure.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, BLUE, PINK, GREY = "#0b1220", "#1d4ed8", "#c2185b", "#64748b"

def num(x):
    try:
        return float(str(x).split()[0])
    except (ValueError, TypeError, IndexError):
        return np.nan

df = pd.read_csv("data/capex_demand.csv")
for c in ["capex_fy2025_usd_b", "ai_cloud_rev_fy2025_usd_b", "capex_growth_pct", "rev_growth_pct"]:
    df[c] = df[c].apply(num)

# The "builders" — hyperscalers spending on AI infrastructure (exclude fabless suppliers).
builders = ["MSFT", "GOOGL", "AMZN", "META", "ORCL"]
b = df[df["ticker"].isin(builders)].set_index("ticker").loc[builders]

big4 = ["MSFT", "GOOGL", "AMZN", "META"]
agg_capex = df[df["ticker"].isin(big4)]["capex_fy2025_usd_b"].sum()

print("== Indicator 2: capex outrunning the demand it serves (FY2025) ==")
print(f"  Big-4 hyperscaler capex (MSFT+GOOGL+AMZN+META): ${agg_capex:.0f}B")
print("  capex growth vs. the cloud/AI revenue it serves:")
for t, r in b.iterrows():
    cg, rg = r["capex_growth_pct"], r["rev_growth_pct"]
    mult = cg / rg if (rg and not np.isnan(rg) and rg != 0) else np.nan
    mult_s = f"{mult:.1f}x" if not np.isnan(mult) else "n/a (rev growth n/s)"
    print(f"    {t:6s} capex {cg:+.0f}%  vs  rev {rg if not np.isnan(rg) else float('nan'):+.0f}%  -> capex outruns demand {mult_s}")

# ROIC break-even (explicit assumptions): annual revenue needed to clear cost-of-capital.
COC, LIFE, MARGIN = 0.10, 6.0, 0.30          # cost of capital, useful life (yr), incremental op margin
factor = (COC + 1/LIFE) / MARGIN              # required annual revenue per $1 of capex
print(f"\n  Break-even (assumptions: CoC {COC:.0%}, life {LIFE:.0f}yr, op-margin {MARGIN:.0%}):")
print(f"    each $1 of AI capex needs ~${factor:.2f}/yr of revenue to clear cost-of-capital")
for t, r in b.iterrows():
    cap, rev = r["capex_fy2025_usd_b"], r["ai_cloud_rev_fy2025_usd_b"]
    if np.isnan(cap) or np.isnan(rev):
        continue
    req = cap * factor
    gap = req - rev
    verdict = "COVERS" if gap <= 0 else f"shortfall ${gap:.0f}B"
    print(f"    {t:6s} capex ${cap:.0f}B -> needs ~${req:.0f}B/yr ; has ${rev:.0f}B -> {verdict}")

# ---- Figure: capex-growth vs revenue-growth divergence ----
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = np.arange(len(b)); w = 0.38
cg = b["capex_growth_pct"].values
rg = b["rev_growth_pct"].values
ax.bar(x - w/2, cg, w, color=BLUE, label="capex growth")
ax.bar(x + w/2, np.nan_to_num(rg, nan=0.0), w, color=GREY, label="cloud/AI revenue growth")
for i, (c, r) in enumerate(zip(cg, rg)):
    ax.text(i - w/2, c + 2, f"{c:.0f}%", ha="center", fontsize=8, color=INK)
    if not np.isnan(r):
        ax.text(i + w/2, r + 2, f"{r:.0f}%", ha="center", fontsize=8, color=GREY)
ax.set_xticks(x); ax.set_xticklabels(b.index)
ax.set_ylabel("YoY growth, FY2025 (%)", fontsize=9)
ax.set_title("Indicator 2 — capex is outrunning the demand it serves", fontsize=10, color=INK)
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.annotate(f"Big-4 2025 capex: ${agg_capex:.0f}B", xy=(0.03, 0.92), xycoords="axes fraction",
            fontsize=8, color=PINK, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/i2_capex_gap.pdf")
print("\nfigure -> figures/i2_capex_gap.pdf")
