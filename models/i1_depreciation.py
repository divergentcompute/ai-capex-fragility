#!/usr/bin/env python3
"""Indicator 1 — depreciation-integrity model.
Reads the SEC-sourced depreciation dataset, computes the disclosed annual
operating-income benefit from server/equipment useful-life extensions (the
'phantom earnings' that exist only because depreciation was slowed), aggregates
it, projects a 2026-28 floor, and isolates the Amazon canary (the one firm that
SHORTENED lives, naming AI obsolescence). Renders a publication figure.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, BLUE, PINK, GREY = "#0b1220", "#1d4ed8", "#c2185b", "#64748b"

df = pd.read_csv("data/depreciation.csv")

def num(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return np.nan

df["benefit"] = df["stated_benefit_usd_b"].apply(num)

# Firms that stretched lives AND disclosed the $ effect = the sourced floor.
stretch = df[(df["direction"] == "stretch") & df["benefit"].notna()].copy()
stretch = stretch.sort_values("benefit", ascending=False)
agg_annual = stretch["benefit"].sum()

# Amazon canary: shortened lives -> the reversal (a cost, not a benefit).
amzn = df[df["ticker"] == "AMZN"].iloc[0]
amzn_dna_increase = num(amzn["impairment_usd_b"])  # +$1.4B annual depreciation

print("== Indicator 1: disclosed annual OI benefit from life-extensions ==")
for _, r in stretch.iterrows():
    print(f"  {r['ticker']:6s}  +${r['benefit']:.2f}B/yr  ({r['life_old_yr']}->{r['life_new_yr']} yr)")
print(f"  AGGREGATE (disclosed): +${agg_annual:.2f}B / year")
print(f"  3yr (2026-28) flat run-rate floor: +${agg_annual*3:.0f}B")
print(f"  Burry top-down estimate (2026-28): ~$176B  -> disclosed floor is "
      f"{agg_annual*3/176*100:.0f}% of it, from {len(stretch)} firms alone")
print(f"  CANARY  AMZN shortened 6->5yr: +${amzn_dna_increase:.1f}B/yr depreciation "
      f"(names AI obsolescence)")

# ---- Figure ----
fig, ax = plt.subplots(figsize=(6.2, 3.6))
labels = list(stretch["ticker"]) + ["AMZN"]
vals = list(stretch["benefit"]) + [-amzn_dna_increase]
colors = [BLUE] * len(stretch) + [PINK]
bars = ax.bar(labels, vals, color=colors, width=0.62)
ax.axhline(0, color=INK, lw=0.8)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + (0.12 if v >= 0 else -0.28),
            f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top",
            fontsize=8, color=INK)
ax.set_ylabel("Annual operating income from\nslower depreciation ($B, disclosed)", fontsize=9)
ax.set_title("Indicator 1 — earnings flattered by depreciation choice", fontsize=10, color=INK)
ax.annotate(f"Disclosed aggregate: +${agg_annual:.1f}B/yr\n(floor under Burry's ~$176B, 2026–28)",
            xy=(0.97, 0.92), xycoords="axes fraction", ha="right", va="top",
            fontsize=8, color=GREY,
            bbox=dict(boxstyle="round,pad=0.4", fc="#f1f5f9", ec=GREY, lw=0.5))
ax.annotate("the canary:\nAmazon reverses", xy=(len(stretch), -amzn_dna_increase),
            xytext=(len(stretch)-0.1, -amzn_dna_increase-1.4), fontsize=8, color=PINK,
            ha="center", arrowprops=dict(arrowstyle="->", color=PINK, lw=0.8))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/i1_earnings_overstatement.pdf")
print("\nfigure -> figures/i1_earnings_overstatement.pdf")
