# AI Capex Fragility — open data & reproducible indicators

The open data and reproducible models behind [Divergent Compute](https://www.divergentcompute.com)'s read on the fragility of the AI build-out.

The premise: the question of whether the AI build-out is paying for itself should be settled from the companies' own filings, not from headlines. Every figure here traces to a primary document, every model runs from the public data in this repo, and the method is falsifiable — if the underlying series turn, the signals turn with them.

## What's here

Three fragility indicators and the two-sided divergence gauge, each a standalone script that reads one public dataset and renders its figure:

| Script | Indicator | Reads | Renders |
|---|---|---|---|
| `models/i1_depreciation.py` | Depreciation integrity — the operating-income benefit of stretched server/equipment useful lives, plus the Amazon canary (the one firm that *shortened* lives, naming AI obsolescence) | `data/depreciation.csv` | `figures/i1_earnings_overstatement.pdf` |
| `models/i2_capex_demand.py` | Capex vs demand — hyperscaler AI capex growth against the cloud/AI revenue it is built to serve, with a labeled ROIC break-even | `data/capex_demand.csv` | `figures/i2_capex_gap.pdf` |
| `models/i3_insider.py` | Insider-selling intensity — discretionary (code-S, no 10b5-1 plan) selling isolated from routine plan sales | `data/insider.csv` | `figures/i3_insider_intensity.pdf` |
| `models/m_signal.py` | M(t) — the market-signal side: a price-only blend of momentum, overextension, and instability (SOXX proxy) | `data/soxx_daily.csv` | `figures/m_signal.pdf` |
| `models/g_signal.py` | G(t) and the divergence gauge **D(t) = M(t) − G(t)** — the market signal against standardized ground-truth deterioration | `data/ground_truth.csv`, `data/soxx_daily.csv` | `figures/divergence_gauge.pdf` |

## Quickstart

```bash
pip install -r requirements.txt
python models/i1_depreciation.py     # run any indicator
python models/g_signal.py            # the divergence gauge
```

Each script prints its key results to stdout and writes a figure to `figures/`. Run from the repository root so the relative `data/` and `figures/` paths resolve.

## On the circular-financing indicator (i4)

Divergent Compute's fragility model includes a fourth indicator — circular financing among the model labs and their hyperscaler funders (the "recycling ratio"). Its methodology is described in the [brief](https://www.divergentcompute.com/brief).

The **edge ledger** behind it is published here as open data — [`data/financing_edges.csv`](data/financing_edges.csv): every disclosed investment, compute commitment, supply, and markup across the AI-compute complex, each carrying its firmness in the source note (PRIMARY = SEC-filed with accession number; REPORTED = credible secondary; soft = LOI / "up to" / 13F estimate, excluded from headlines). The receipts are open — filter to PRIMARY for filed-only edges.

The indicator's compute script is **held** for now: its recycling-ratio basis is being reconciled to the canonical funded-cash figure used in the brief, and we don't publish code we wouldn't stand behind. It follows once that lands — revised in public, including the parts that aren't finished.

## Data

See [`data/README.md`](data/README.md) for the source and schema of each dataset. All figures are computed from these files; nothing is hand-entered downstream.

## License

- **Code** (`models/`): MIT — see [`LICENSE`](LICENSE).
- **Data** (`data/`): Creative Commons Attribution 4.0 (CC BY 4.0). Reuse freely with attribution to Divergent Compute (divergentcompute.com).

## Citation

If you use this data or these models, please cite it — see [`CITATION.cff`](CITATION.cff) (GitHub renders a "Cite this repository" button from it).
