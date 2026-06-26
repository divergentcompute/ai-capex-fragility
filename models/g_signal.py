#!/usr/bin/env python3
"""G(t) and the divergence gauge  D(t) = M(t) - G(t)   (WB-BURRY divergence, v1).

The paper (Eq. divergence, sec:divergence) specifies:
    D(t) = M(t) - G(t),     G(t) = sum_j beta_j * g_j(t)
with M(t) the market-signal side (m_signal.py) and the g_j(t) four standardized
GROUND-TRUTH series: AI-attributed layoffs, discretionary insider intensity, the
depreciation-flatter run-rate, and the capex-vs-demand gap.

SIGN CONVENTION (stated, not hidden). Each g_j is a *deterioration* series
(higher = worse fundamentals). G(t) is ground-truth STRENGTH, which deteriorations
lower; under equal weights G(t) = - mean_j z(g_j). Then D = M - G reads as
"price euphoria minus fundamental strength": it WIDENS when the surface (M) rises
while the foundations (G) erode. A healthy boom has M and G rising together
(D ~ flat); a fragile one has M up while G falls (D widening) -- the H1-2026
signature the paper names.

v1 HONESTY (the unfit, descriptive first cut the paper flags):
  * beta_j = EQUAL weights. The beta calibration is the one genuinely judgment-
    based step -- Michael's call -- left equal on purpose.
  * z-scores are over the available window (DESCRIPTIVE, like M(t) v1), not a
    look-ahead-free trailing standardization (a Phase-2 step).
  * DATA: the AI-attributed-layoff series is the documented mover (Jan ~7% ->
    May ~40% of tech cuts citing AI). The other three are carried as quarterly
    LEVELS/trends pending proper panels -- a sourcing task (Author-A) for v2. So
    v1's MOVEMENT is layoff-led by design; treat the non-layoff slopes as
    placeholders, not fitted series. Quarterly cadence: the two quarters before
    H1-2026 for context, then the divergence window itself.

Data:    data/soxx_daily.csv (M side) + data/ground_truth.csv (G side)
Renders: figures/divergence_gauge.pdf (+ burry-figures/divergence_gauge.png)
"""
import csv, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, BLUE, PINK, GOLD, GREY = "#0b1220", "#1d4ed8", "#c2185b", "#b45309", "#94a3b8"

def zscore(a):
    a = np.array(a, float); m = np.nanmean(a); s = np.nanstd(a, ddof=1)
    return (a - m) / s if s > 0 else (a - m)

# ---- M(t): rebuild the market signal exactly as m_signal.py does ----
rows = []
with open("data/soxx_daily.csv") as f:
    for r in csv.DictReader(f):
        rows.append((r["date"], float(r["close"])))
dates = [r[0] for r in rows]; px = np.array([r[1] for r in rows]); n = len(px)
MOM, SMA, VOL = 63, 50, 20
mom = np.full(n, np.nan); over = np.full(n, np.nan); vol = np.full(n, np.nan)
logret = np.array([np.nan] + [math.log(px[i] / px[i-1]) for i in range(1, n)])
for i in range(n):
    if i >= MOM:   mom[i]  = px[i] / px[i-MOM] - 1
    if i >= SMA-1: over[i] = px[i] / np.mean(px[i-SMA+1:i+1]) - 1
    if i >= VOL:   vol[i]  = np.nanstd(logret[i-VOL+1:i+1], ddof=1) * math.sqrt(252)
M_daily = np.nanmean(np.vstack([zscore(mom), zscore(over), zscore(vol)]), axis=0)

def quarter_end_M(qlabel):
    """M at the last available trading day in (or before) the quarter."""
    yr = int(qlabel[:4]); q = int(qlabel[-1]); endmonth = q * 3
    best = None
    for i, d in enumerate(dates):
        dy, dm = int(d[:4]), int(d[5:7])
        if (dy < yr or (dy == yr and dm <= endmonth)) and not np.isnan(M_daily[i]):
            best = i
    return M_daily[best] if best is not None else np.nan

# ---- G(t): the four ground-truth deterioration series ----
COMPS = ["ai_layoff_share", "insider_disc_bn", "capex_gap_bn"]   # 3 live series; depr_phantom dropped (held constant -> zero variance), carried as static annotation
gq = []; comp = {k: [] for k in COMPS}
with open("data/ground_truth.csv") as f:
    for r in csv.DictReader(f):
        gq.append(r["quarter"])
        for k in COMPS: comp[k].append(float(r[k]))

Z = {k: zscore(comp[k]) for k in COMPS}
det = np.mean(np.vstack([Z[k] for k in COMPS]), axis=0)   # equal-weight deterioration composite
G = -det                                                  # ground-truth STRENGTH
M_q = np.array([quarter_end_M(q) for q in gq])
D = M_q - G                                               # the divergence

print("== Divergence gauge  D(t) = M(t) - G(t)   (v1: equal-weight, descriptive) ==")
print(f"  window: {gq[0]} -> {gq[-1]}  ({len(gq)} quarters)")
for i, q in enumerate(gq):
    print(f"  {q}:  M={M_q[i]:+.2f}   G={G[i]:+.2f}   D={D[i]:+.2f}")
print(f"  D widened {D[0]:+.2f} -> {D[-1]:+.2f}   (+{D[-1]-D[0]:.2f} over the window)")
print("  ground-truth deterioration now (z): " +
      " | ".join(f"{k.split('_')[0]} {Z[k][-1]:+.2f}" for k in COMPS))

# ---- figure ----
x = np.arange(len(gq))
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.4, 6.2), sharex=True,
                               gridspec_kw={"height_ratios": [1, 1]})
ax1.plot(x, M_q, color=BLUE, lw=2.0, marker="o", label="M(t) — market signal (price)")
ax1.plot(x, G,   color=PINK, lw=2.0, marker="o", label="G(t) — ground-truth strength")
ax1.axhline(0, color=GREY, lw=0.7, ls=":")
ax1.fill_between(x, M_q, G, where=(M_q > G), color=GOLD, alpha=0.18, label="divergence (M above G)")
ax1.set_ylabel("standardized (z)", fontsize=8.5)
ax1.set_title("The two tapes: price pulling away as ground truth erodes", fontsize=9.5, color=INK)
ax1.legend(frameon=False, fontsize=7.5, loc="upper left"); ax1.spines[["top", "right"]].set_visible(False)
ax2.plot(x, D, color=INK, lw=2.2, marker="o", label="D(t) = M(t) − G(t)")
ax2.axhline(0, color=GREY, lw=0.7, ls=":")
ax2.plot(len(gq)-1, D[-1], "o", color=PINK, ms=7)
ax2.annotate(f"D = {D[-1]:+.2f}", (len(gq)-1, D[-1]), xytext=(-8, 8), textcoords="offset points",
             fontsize=8, color=PINK, ha="right", fontweight="bold")
ax2.set_ylabel("divergence (z)", fontsize=8.5)
ax2.set_title("D(t) — the divergence, widening across H1 2026", fontsize=9.5, color=INK)
ax2.legend(frameon=False, fontsize=7.5, loc="upper left"); ax2.spines[["top", "right"]].set_visible(False)
ax2.set_xticks(x); ax2.set_xticklabels(gq, fontsize=8)
fig.tight_layout()
fig.savefig("figures/divergence_gauge.pdf", bbox_inches="tight")
PNG = "figures/divergence_gauge.png"
try:
    fig.savefig(PNG, dpi=150, bbox_inches="tight")
    print(f"\nfigure -> figures/divergence_gauge.pdf\npng    -> {PNG}")
except Exception as e:
    print("png skipped:", e)
