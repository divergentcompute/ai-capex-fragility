#!/usr/bin/env python3
"""Indicator 3 — insider-selling intensity (done the non-naive way).

The naive read ("insiders sold $X") is noise: the largest dollar figures are
routine 10b5-1 plan sales (Huang $1.05B, Samueli $749M, Hastings $184M) that we
deliberately score LOW. The signal is DISCRETIONARY code-S — sales with no
detected 10b5-1 plan — especially founder/CEO discretionary exits and multi-officer
clusters. This model isolates discretionary from plan selling, ranks intensity,
flags clusters and governance events, and names the clean comparators (insiders
NOT selling: GOOGL, META, AMZN, LLY).

Accuracy-first: $ parsed only where clean; "0" kept as zero; NOT_SOURCED kept NaN;
PRIMARY vs aggregator distinction preserved in the underlying sheet notes.
Renders the discretionary-vs-plan figure.
"""
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, BLUE, PINK, GREY = "#0b1220", "#1d4ed8", "#c2185b", "#94a3b8"

df = pd.read_csv("data/insider.csv")

def usd_b(s):
    """Leading USD figure -> billions. '0'->0.0, NOT_SOURCED/none -> NaN."""
    if not isinstance(s, str):
        return np.nan
    t = s.strip()
    if t.upper().startswith("NOT_SOURCED"):
        return np.nan
    m = re.match(r"\$?(\d+(?:\.\d+)?)\s*([BM])?", t)
    if not m:
        return np.nan
    val = float(m.group(1)); unit = m.group(2)
    if unit == "M":
        return val / 1000.0
    if unit == "B":
        return val
    return 0.0 if val == 0 else np.nan      # bare number only trusted when it's 0

df["disc_b"] = df["discretionary_sell_usd"].apply(usd_b)
df["plan_b"] = df["plan_sell_usd"].apply(usd_b)
df["score"] = pd.to_numeric(df["insider_score"], errors="coerce")

# cluster / governance / buying flags.
# Cluster is CURATED, not keyword-matched: the sheets that affirm a real
# discretionary multi-officer cluster are AVGO (all 5 C-suite, no plan), NFLX
# (Feb + May multi-officer, no plan), SNOW (officer cluster). A keyword match
# mis-fires on META ("NO clustering near negative events") and MRVL ("cluster …
# XML-verified code M/F NOT code S"), which say the opposite — so we don't use it.
CLUSTER = {"AVGO", "NFLX", "SNOW"}
def flag(ticker, note):
    t = str(note).lower()
    f = []
    if ticker in CLUSTER:
        f.append("cluster")
    if "indict" in t or "doj" in t or "investigation" in t or "departure" in t or "fiduciary" in t:
        f.append("governance")
    if "buy signal" in t or "bought" in t:
        f.append("insider-buying")
    return ",".join(f)
df["flags"] = [flag(tk, n) for tk, n in zip(df["ticker"], df["source_note"])]

# ---- intensity ranking (by the sheet's normalized I3 score) ----
ranked = df.sort_values("score", ascending=False)
print("== Indicator 3: insider-selling intensity (discretionary, not plan) ==")
print("  rank by normalized I3 score | discretionary $ vs 10b5-1 plan $ | top seller")
for _, r in ranked.iterrows():
    d = f"${r['disc_b']:.2f}B" if not np.isnan(r["disc_b"]) else "n/s"
    p = f"${r['plan_b']:.2f}B" if not np.isnan(r["plan_b"]) else "n/s"
    sc = f"{r['score']:.0f}" if not np.isnan(r["score"]) else "n/s"
    fl = f"  [{r['flags']}]" if r["flags"] else ""
    print(f"    {r['ticker']:6s} score {sc:>3s} | disc {d:>7s}  plan {p:>7s} | "
          f"{r['top_seller'][:34]:34s} {r['top_seller_usd']}{fl}")

# ---- discretionary concentration ----
disc = df[df["disc_b"].notna() & (df["disc_b"] > 0)].sort_values("disc_b", ascending=False)
tot_disc = disc["disc_b"].sum()
print(f"\n  sourced discretionary code-S (no detected 10b5-1): ${tot_disc:.2f}B across {len(disc)} firms")
cum = 0
for _, r in disc.iterrows():
    cum += r["disc_b"]
    print(f"    {r['ticker']:6s} ${r['disc_b']:.3f}B  ({r['disc_b']/tot_disc*100:4.1f}%, cum {cum/tot_disc*100:4.1f}%)")
print(f"    => top-3 ({', '.join(disc['ticker'].head(3))}) = "
      f"{disc['disc_b'].head(3).sum()/tot_disc*100:.0f}% of sourced discretionary selling (concentrated, not broad)")

# ---- clean comparators: insiders NOT selling discretionarily ----
clean = df[(df["disc_b"] == 0)].sort_values("score")
print(f"\n  clean comparators (≈$0 discretionary code-S): "
      f"{', '.join(clean['ticker'])}")
buys = df[df["flags"].str.contains("insider-buying")]
print(f"  insider BUYING present: {', '.join(buys['ticker'])}")
print(f"  not sourced (carried, not scored): "
      f"{', '.join(df[df['disc_b'].isna()]['ticker'])}")

# ================= FIGURE: discretionary vs plan =================
# firms with a clean discretionary figure, plus a couple of clean comparators
show = df[df["disc_b"].notna()].copy().sort_values("disc_b", ascending=True)
y = np.arange(len(show)); h = 0.38
fig, ax = plt.subplots(figsize=(6.6, 5.0))
ax.barh(y + h/2, show["disc_b"].values, h, color=PINK, label="discretionary (no 10b5-1) — the signal")
ax.barh(y - h/2, np.nan_to_num(show["plan_b"].values), h, color=GREY,
        label="10b5-1 plan — scored low")
ax.set_yticks(y); ax.set_yticklabels(show["ticker"], fontsize=8)
ax.set_xlabel("insider code-S sales, Jan 2025 – Jun 2026 ($B)", fontsize=9)
ax.set_title("Indicator 3 — the signal is discretionary selling, not plan selling",
             fontsize=10, color=INK)
ax.legend(frameon=False, fontsize=7.5, loc="lower right")
# annotate the marquee discretionary items
notes = {"DELL": "Michael Dell (founder)\n$2.22B, no 10b5-1",
         "NVDA": "Stevens (dir.) $802M\nno detected plan",
         "AVGO": "all 5 C-suite\nselling, no plan"}
for t, txt in notes.items():
    if t in list(show["ticker"]):
        i = list(show["ticker"]).index(t)
        ax.annotate(txt, xy=(show["disc_b"].iloc[i], i + h/2),
                    xytext=(show["disc_b"].iloc[i] + 0.18, i + h/2),
                    fontsize=6.8, color=INK, va="center")
ax.text(0.98, 0.04, "clean comparators ≈$0 discretionary:\nGOOGL · META · AMZN · LLY · GE",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=7, color=BLUE,
        bbox=dict(boxstyle="round,pad=0.4", fc="#eff6ff", ec=BLUE, lw=0.5))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/i3_insider_intensity.pdf")
print("\nfigure -> figures/i3_insider_intensity.pdf")
