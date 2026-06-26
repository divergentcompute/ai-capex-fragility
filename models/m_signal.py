#!/usr/bin/env python3
"""M(t) --- the market-signal side of the divergence gauge, as a triple-component blend.

The paper specifies D(t) = M(t) - G(t) with M(t) the "normalized momentum of AI-exposed
equity (SOXX proxy)." The June-2026 tape showed that pure momentum misses the story: the
signal is not just high, it is high, overextended, and unstable. So M(t) is built here from
three independent, price-only components --- no fundamentals series required:

  1. Momentum     --- 63-day trailing return
  2. Overextension--- price / SMA-50 - 1   (how far above its own trend)
  3. Instability  --- 20-day annualized realized volatility

Each is standardized (z-score) and equal-weighted into M(t). Equal weights are a reasoned
default, not a fit --- the same honest posture as the G-side beta weights, which remain the
one judgment-based calibration and are set separately.

NORMALIZATION CAVEAT (stated, not hidden): v1 standardizes over the full sample, so M(t) is
DESCRIPTIVE --- it places today's reading in the window's historical context. A real-time
tradeable signal needs trailing/expanding standardization (no look-ahead); that is a Phase-2
calibration step, flagged here rather than glossed.

Data: data/soxx_daily.csv (Yahoo Finance, SOXX, fetched 2026-06-19, through 2026-06-18).
Renders: figures/m_signal.pdf  (+ burry-figures/m_signal.png for the Read & Review page)
"""
import csv, math, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, BLUE, PINK, GOLD, GREY = "#0b1220", "#1d4ed8", "#c2185b", "#b45309", "#94a3b8"

rows=[]
with open("data/soxx_daily.csv") as f:
    for r in csv.DictReader(f):
        rows.append((r["date"], float(r["close"])))
dates=[r[0] for r in rows]; px=np.array([r[1] for r in rows]); n=len(px)
MOM, SMA, VOL = 63, 50, 20

def zscore(a):
    a=np.array(a, float); m=np.nanmean(a); s=np.nanstd(a, ddof=1)
    return (a-m)/s

mom=np.full(n, np.nan); over=np.full(n, np.nan); vol=np.full(n, np.nan)
logret=np.array([np.nan]+[math.log(px[i]/px[i-1]) for i in range(1,n)])
for i in range(n):
    if i>=MOM:               mom[i]=px[i]/px[i-MOM]-1
    if i>=SMA-1:             over[i]=px[i]/np.mean(px[i-SMA+1:i+1])-1
    if i>=VOL:               vol[i]=np.nanstd(logret[i-VOL+1:i+1], ddof=1)*math.sqrt(252)

z1, z2, z3 = zscore(mom), zscore(over), zscore(vol)
M=np.nanmean(np.vstack([z1,z2,z3]), axis=0)          # equal-weight blend
valid=~np.isnan(M)

# ---- current reading + context ----
cur=M[-1]; Mv=M[valid]
pct=(Mv<cur).mean()*100
print("== M(t) --- market-signal triple blend (SOXX) ==")
print(f"  window: {dates[0]} -> {dates[-1]}  ({n} sessions)")
print(f"  CURRENT M = {cur:+.2f} z   ({pct:.0f}th percentile of the window)")
print(f"  component z-scores now:  momentum {z1[-1]:+.2f} | overextension {z2[-1]:+.2f} | instability {z3[-1]:+.2f}")
print(f"  raw now: 63d return {mom[-1]*100:+.0f}% | price/SMA50 {over[-1]*100:+.1f}% | 20d vol {vol[-1]*100:.0f}%")
# contrast: the calm grind (find min M and a representative late-2025 date)
imin=int(np.nanargmin(np.where(valid, M, np.nan)))
print(f"  calm-grind low: M={M[imin]:+.2f} on {dates[imin]}  (raw vol then {vol[imin]*100:.0f}%)")
imax=int(np.nanargmax(np.where(valid, M, np.nan)))
print(f"  peak stretch:   M={M[imax]:+.2f} on {dates[imax]}")

# ---- figure ----
x=np.arange(n)
fig,(axp,axm)=plt.subplots(2,1,figsize=(7.4,6.4),sharex=True,
                           gridspec_kw={"height_ratios":[1.25,1]})
sma_full=np.array([np.mean(px[i-SMA+1:i+1]) if i>=SMA-1 else np.nan for i in range(n)])
axp.plot(x, px, color=BLUE, lw=1.4, label="SOXX close")
axp.plot(x, sma_full, color=GOLD, lw=1.2, ls="--", label="50-day average")
axp.set_ylabel("SOXX ($)", fontsize=8.5); axp.legend(frameon=False, fontsize=7.5, loc="upper left")
axp.set_title("The market signal — price tearing away from its own trend", fontsize=9.5, color=INK)
axp.spines[["top","right"]].set_visible(False)

for z,c,lab in [(z1,GREY,"momentum"),(z2,GOLD,"overextension"),(z3,PINK,"instability")]:
    axm.plot(x, z, color=c, lw=0.9, alpha=0.45, label=lab)
axm.plot(x, M, color=INK, lw=2.0, label="M(t) blend")
axm.axhline(0, color=GREY, lw=0.7, ls=":")
axm.plot(n-1, cur, "o", color=PINK, ms=6)
axm.annotate(f"M = {cur:+.2f}", (n-1,cur), xytext=(-8,8), textcoords="offset points",
             fontsize=8, color=PINK, ha="right", fontweight="bold")
axm.set_ylabel("standardized (z)", fontsize=8.5)
axm.set_title("M(t) — standardized triple blend (momentum + overextension + instability)",
              fontsize=9.5, color=INK)
axm.legend(frameon=False, fontsize=7.5, ncol=4, loc="upper left")
axm.spines[["top","right"]].set_visible(False)
ticks=[i for i in range(0,n,max(1,n//7))]
axm.set_xticks(ticks); axm.set_xticklabels([dates[i][:7] for i in ticks], fontsize=7, rotation=0)
fig.tight_layout()
fig.savefig("figures/m_signal.pdf", bbox_inches="tight")
PNG="figures/m_signal.png"
try: fig.savefig(PNG, dpi=150, bbox_inches="tight"); print(f"\nfigure -> figures/m_signal.pdf\npng    -> {PNG}")
except Exception as e: print("png skipped:", e)
