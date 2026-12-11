# Lower-secondary school completion | South Asia

A reproducible Python/pandas practice case study using official UNESCO Institute for Statistics estimates published by the World Bank. Project status: ready to run and review; not represented as professional or client work.

**Decision question:** Where is the female–male completion gap widest among the countries with comparable 2024 figures, and does a small gap necessarily mean high completion?

![2024 horizontal bar chart: Bangladesh +20.8 percentage points, India +2.0, Pakistan −2.5](output/completion_gap_2024.png)

## Findings

| Country | Female rate | Male rate | Female minus male |
|---|---:|---:|---:|
| Bangladesh | 84.7% | 63.9% | +20.8 pp |
| India | 88.3% | 86.3% | +2.0 pp |
| Pakistan | 54.5% | 57.0% | −2.5 pp |

- Bangladesh has the widest 2024 gap in this **three-country subset**. Its male rate merits closer investigation; the data alone do not tell us why.
- India's gap is small and both reported rates are above 86%. Pakistan also has a small absolute gap, but both rates are below 60%. Assess the levels and the gap together.
- The input also contains Sri Lanka (2023) and Nepal (2025), preserved in a separate scorecard and excluded from the 2024 comparison. The snapshot cannot support any time-trend or causal claim.

## Run locally

Python 3.10+ required. No API key or live data request is needed. From this folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS/Linux use `.venv/bin/python` after creating the environment. See [source and measurement notes](DATA-SOURCES.md) before quoting findings.

## Methods and outputs

1. Validate the input fields, source IDs, and unique country–year–sex keys.
2. Pivot female and male values into one row per country and year. Keep only pairs with both observations; never substitute zero or mix years.
3. Compute female rate minus male rate in percentage points. Compare 2024 only and use a zero baseline.
4. Export the [comparison](output/comparison_2024.csv), [all pairs](output/all_available_pairs.csv), [country-year coverage](output/pair_coverage.csv), and the [chart](output/completion_gap_2024.png).

**Skills:** pandas ingestion, validation, reshaping, year filtering, visualisation, and automated checks.

**Practice extension:** Pull annual figures from the official indicators, build a five-year series with matching years for each country, and explain how missing observations affect the comparison. Rerun and explain a contribution before describing it as your own résumé work.
