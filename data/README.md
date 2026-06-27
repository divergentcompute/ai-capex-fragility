# Datasets

Every figure in this repository is computed from these files — nothing is hand-entered downstream. Values are traced to primary sources in each row's `source_note` (SEC accession numbers, XBRL CIKs, EDGAR Form 4). Cells marked `NOT_SOURCED` are deliberately flagged as not yet traced to a primary filing; they are carried for transparency, never used as if sourced.

**License:** Creative Commons Attribution 4.0 (CC BY 4.0) — reuse freely with attribution to Divergent Compute (divergentcompute.com).

## depreciation.csv — indicator i1
Per-firm server/equipment useful-life changes and the disclosed operating-income effect of stretching them.
Columns: `ticker`, `ppe_depreciable_usd_b`, `life_old_yr`, `life_new_yr`, `stated_benefit_usd_b` (disclosed OI benefit), `annual_dna_usd_b`, `impairment_usd_b`, `direction` (`stretch` | `shorten`), `source_note`.

## capex_demand.csv — indicator i2
Hyperscaler AI capex against the cloud/AI revenue it is built to serve.
Columns: `ticker`, `capex_fy2024_usd_b`, `capex_fy2025_usd_b`, `ai_cloud_rev_fy2024_usd_b`, `ai_cloud_rev_fy2025_usd_b`, `rpo_backlog_usd_b`, `capex_growth_pct`, `rev_growth_pct`, `source_note`.

## insider.csv — indicator i3
Insider selling, separating discretionary (no detected 10b5-1 plan) from routine plan sales.
Columns: `ticker`, `insider_score`, `discretionary_sell_usd`, `plan_sell_usd`, `top_seller`, `top_seller_usd`, `top_seller_plan`, `window`, `source_note`.

## soxx_daily.csv — market signal M(t)
Daily closing price of the SOXX semiconductor ETF, the market-signal proxy.
Columns: `date` (YYYY-MM-DD), `close`.

## ground_truth.csv — ground-truth signal G(t)
Quarterly standardized ground-truth deterioration series.
Columns: `quarter`, `ai_layoff_share`, `insider_disc_bn`, `depr_phantom_bn`, `capex_gap_bn`.

## financing_edges.csv — circular-financing edge ledger (indicator i4)
The directed financing graph of the AI-compute complex: who invests in, buys compute from, supplies, or marks up whom. The compute script that *scores* i4 is held pending a recycling-basis reconciliation (see the main README); this file is the underlying evidence, published open.
Columns: `from`, `to`, `type` (`invests` | `buys_compute` | `supplies` | `marks_up`), `amount_usd` (raw disclosed text — dollars where clean, otherwise share counts / GW / "up to" language; parse to USD only where unambiguous), `period`, `source_note`.
Firmness is read from `source_note`: **PRIMARY** (SEC-filed, accession cited) > **REPORTED** (credible secondary) > **soft** (LOI / "up to" / 13F estimate — excluded from headline figures). Filter to PRIMARY for filed-only edges.
