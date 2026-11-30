# audit_v3 — corrected Polk County BRFSS analysis (2011–2025)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jsemprini/polk-brfss-test/blob/main/audit_v3/polk_brfss_analysis_v3.ipynb)

This folder holds the corrected analysis after a review of `audit_v2/`. It adopts the audit's valid corrections and
adds four checks. `test_v1/` (original) and `audit_v2/` (audit) are left unchanged.

- **`AUDIT_REPORT.md`** — my review of audit_v2, finding by finding, with the evidence for each verdict.
- **`polk_brfss_analysis_v3.ipynb`** — the Colab-ready notebook, executed, with a markdown explanation of every step.
- **`brfss_polk.py`** — loading, county matching and validation, harmonisation, and all survey estimators.
- **`outputs/tables/`**, **`outputs/figures/`** — 25 CSV tables and 6 PNG figures written by the notebook.

## Run it

Click **Open in Colab** and choose **Runtime → Run all** (about one minute). The first cell clones this repository so
the data in `../data/` are available. Locally, run the notebook from this folder.

## What changed from test_v1

| Change | Source |
| --- | --- |
| Quit attempts 2021–2025 from the state-added items `SATQ21` (2021), `SACUQ2` (2022–2024), `SATQ1` (2025) | audit_v2 A1 |
| `_LCPWTV1` (2022, Form A) and `_LCPWTV2` (2024, Form B) for the quit item | audit_v2 A2 |
| 2023 quit item weighted with CDC combined version weights (not on the single-version cell questionnaire) | new |
| Quit series modelled with a break at 2021, when the item moved to a state-added section | new |
| Polk county assignment validated against `_LLCPM13`, the county raking group (2013–2025) | new |
| Post-2020 quit nonresponse traced to interview breakoff; reweighting sensitivity | new |
| Lone-PSU strata centred instead of dropped; Kish effective n in flags; BH q-values | audit_v2 A4, A9, A11 |
| Folder-independent paths | audit_v2 A5 |
| Wording: no "success" claims from the quit ratio; non-significance not read as equality | audit_v2 A7, A8, A10 |

## Key results

| Area | Smoking 2021–25 % | Quit attempt 2016–20 % | Quit attempt 2021–25 % (95% CI) |
| --- | --- | --- | --- |
| Polk County | 12.7 | 51.7 | 46.6 (40.5–52.8) |
| Nearby counties | 10.6 | 52.0 | 47.8 (40.6–55.2) |
| Other metro counties | 13.1 | 53.6 | 46.3 (42.4–50.3) |
| Iowa overall | 13.5 | 52.2 | 46.3 (44.2–48.3) |

Statewide quit attempts drop 6.4 points at 2021 (95% CI −10.3 to −2.4), when the item moved; comparisons across 2021
are therefore not read as a trend.

![Figure 2](outputs/figures/fig2_quit_attempt_trends.png)

## Output tables

| File | Contents |
| --- | --- |
| `table0_quit_item_inventory.csv` | Quit item source, form, eligible smokers, valid answers, breakoff-related missingness by year |
| `table1_study_population.csv` | Weighted characteristics by geography |
| `table2`–`table4` | Annual smoking, quit attempts, quit ratio by geography (n, unweighted %, weighted % and CI, effective n, flag) |
| `table5_trend_tests.csv`, `table5q_quit_attempt_segmented_trend.csv` | Slopes, divergence; segmented quit model |
| `table5b_period_estimates.csv`, `table5c_polk_contrasts_by_period.csv` | 5-year period estimates; Polk minus comparators |
| `table6`–`table8` (+`6b`) | Polk subgroup estimates (smoking, quit attempts, quit ratio; age-adjusted smoking) |
| `table9_polk_disparity_gaps.csv` | Gaps, ratios, gap changes, p and BH q |
| `table10*` | Polk smoker profile; 2023 menthol context |
| `table11*` | Sensitivity analyses and quit-break sensitivity |
| `tableA1`–`tableA5` | County crosswalk, sample sizes, county validation, `samplics` check, published benchmarks |

Data source: Iowa HHS BRFSS public-use files (<https://hhs.iowa.gov/brfss-public-data>), in `../data/`.
