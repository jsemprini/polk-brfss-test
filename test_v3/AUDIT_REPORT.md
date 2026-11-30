# Audit of audit_v2: Polk County BRFSS smoking analysis

Review date: November 30, 2026. Reviewed: `audit_v2/` at commit `0695e4c`, against `test_v1/` (the original analysis) and
the raw files, codebooks and questionnaires in this repository.

## Verdict

I agree with most of audit_v2, including its most important correction: Iowa kept asking the cigarette
quit-attempt question in 2021–2025, and the original report was wrong to say it stopped. I reproduced the audit's key
numbers to the decimal. I disagree on one method choice and one interpretation, and add three checks the audit did not
make. None changes the smoking findings; one changes how the extended quit-attempt series should be read.

| Topic | audit_v2 position | My verdict | Effect on results |
| --- | --- | --- | --- |
| Quit attempts 2021–2025 (A1) | Recover from `SATQ21`, `SACUQ2`, `SATQ1` | **Agree.** The wording is identical to `STOPSMK2` in every questionnaire | Adds five years. Polk 2021–2025: 46.6% (95% CI 40.5–52.8) |
| Version weights 2022/2024 (A2) | `_LCPWTV1`, `_LCPWTV2` | **Agree**, with a 2023 refinement (new issue 3) | Under 1 point |
| Trend across 2021 | Single linear decline: −0.76 points/year statewide; Polk −8.6 points from 2011–13 to 2023–25 | **Disagree.** The series steps down 6.4 points at 2021, when the item moved, and is roughly flat after | Cross-2021 declines should not be read as a trend |
| County rule (A3) | Conservative rule; accuracy "cannot be measured" | **Partly disagree.** It can be measured for Polk with `_LLCPM13`, and the original rule is at least as accurate | Polk smoking 12.7% under every rule |
| Missing quit answers (A12) | Mechanism not established; worst-case bounds | **Refine.** Over 95% are interviews that ended before the state-added section; reweighting moves estimates under 0.1 point | Bounds overstate the uncertainty |
| A4–A11 | Lone PSUs, paths, weight wording, interpretation, multiplicity, precision | **Agree** | Wording and code fixes; estimates unchanged |

## Finding-by-finding review

| Finding | My verdict | Evidence checked |
| --- | --- | --- |
| A1. Post-2020 quit attempts omitted | **Agree** (original error) | The 2021–2025 questionnaires ask the `STOPSMK2` wording verbatim, of current smokers (2021 p. 16, 2022 p. 21, 2023 p. 12, 2024 pp. 22–23, 2025 p. 19). 831–1,157 valid answers a year statewide (458–518 in the split-form years). The original codebook search missed these state-added items. |
| A2. Version weights for split forms | **Agree** | Every 2022 answer is on version 1 (`QSTVER` 11/21) and every 2024 answer on version 2 (12/22). |
| A3. County accuracy overstated | **Partly agree** | Right that 99.74% region agreement is not county accuracy and that ambiguous aliases were resolved by list order. Wrong that accuracy cannot be measured, and the stricter rule is not more accurate for Polk (new issue 2). |
| A4. Lone-PSU strata dropped silently | **Agree** | Five strata with one PSU (2021: 1, 2022: 1, 2024: 3). Centering changes standard errors by under 0.01 points. |
| A5. Notebook path broken | **Agree** | The notebook hard-coded `analysis/`; the files were committed under `test_v1/`. |
| A6. Weight description too strong | **Agree** | Codebooks from 2013 list county raking margins (`_LLCPM13`–`_LLCPM16`). Polk is its own raking cell. |
| A7. Quit ratio is not quit success | **Agree** | It is a stock measure shaped by initiation, age, mortality and migration. |
| A8. Non-significance is not equality | **Agree** | "No different" should read "no difference detected". |
| A9. Multiplicity | **Agree** | Education gap change: p = 0.045, BH q = 0.158 (v3); exploratory. |
| A10. "Parallel pre-trends" claim | **Agree** | A full-series interaction is not a pre-treatment test for any defined exposure. |
| A11. Precision of menthol estimate | **Agree** | Black smokers, 2023: n = 60, Kish effective n = 23.1; statewide context only. |
| A12. Missing data | **Agree, refined** | Response fell from 99%+ to 90–95% after 2020; the cause is identifiable (new issue 4). |

The audit's reproduction of the 17 original tables, its source hashing and its `samplics` cross-checks are sound. Using
its choices I reproduce its corrected Polk estimate exactly: 46.8% under the original county rule with `_LLCPWT` in
2023, and 45.8–46.0% under its county rule.

## New issues the audit missed

### 1. The quit-attempt series breaks at 2021

Statewide, quit attempts fall slowly before 2021 (−0.47 points/year, p = 0.013), drop 6.4 points at 2021 (95% CI −10.3
to −2.4; p = 0.002) and edge up afterwards (+0.77 points/year). A single straight line (−0.77 points/year) reads that
one-time step as a steady decline. The step coincides with the item's move from the CDC core to a state-added section
late in the interview, split forms in 2022 and 2024, and the pandemic. The data cannot separate a real drop from a
measurement effect. The step is not explained by interview completion: −5.9 points among complete interviews only
(p = 0.005) and −6.2 after breakoff reweighting. Polk shows a similar but imprecise step (−4.4 points, 95% CI −16.6 to
7.8). Statements that quit attempts fell 7.6 points statewide and 8.6 in Polk should read "lower after the 2021
change". Comparisons within a period, and between groups or areas in the same period, are unaffected.
(`outputs/tables/table5q_quit_attempt_segmented_trend.csv`, `table11b_quit_break_sensitivity.csv`)

### 2. County accuracy can be measured for Polk

`_LLCPM13`, the "counties" raking margin, places Polk in its own category every year from 2013 (code 1, 2 or 3
depending on year). The state builds it from its county code, independently of the typed county name. Against it,
2013–2025:

| Text rule | Polk respondents | Sensitivity | Positive predictive value | False positives | True Polk unassigned |
| --- | --- | --- | --- | --- | --- |
| Original / v3 (permissive) | 12,847 | 95.4% | 99.80% | 26 | 605 |
| audit_v2 (conservative) | 12,750 | 94.8% | 99.87% | 17 | 695 |

The stricter rule removed 9 false positives but dropped 88 respondents who are in Polk ("urbandale", "grimes",
"clive", "pulk"). v3 keeps the original rule and reports the conservative one as a sensitivity. The audit's 99.95%
"agreement" counts thousands of correctly excluded non-Polk respondents and is not informative. The same margin isolates
Linn, Black Hawk, Woodbury and Marshall in some years, with predictive values of 99–100% under both rules.
(`outputs/tables/tableA3_*`)

### 3. The 2023 item was not asked on every questionnaire

In 2023 the item ran on versions 1 and 2 but not on the single-version cell questionnaire (`QSTVER` 20; 34 smokers).
The audit weighted 2023 with `_LLCPWT` and counted those 34 as nonrespondents, so its 2023 response rate (92.3%) is 95.1%
among smokers who were asked. v3 uses the CDC combined-version weight (`_LCPWTVk × n_k / (n_1 + n_2)`). Polk 2021–2025
moves from 46.8% to 46.6%.

### 4. Missing post-2020 answers come from interview breakoff

Of 369 eligible smokers with no answer in 2021–2025, 358 (97%) are partial-complete interviews (`DISPCODE` 1200) that
ended before the state-added section. Reweighting respondents within year × age × sex × education cells to all eligible
smokers changes Polk 2021–2025 from 46.58% to 46.57% and Iowa from 46.3% to 46.3%. The audit's worst-case bounds
(41.0–51.9% for Polk) are valid but much wider than this mechanism implies.

## Corrected v3 results

| Area | Current smoking 2021–25 % (age-adjusted) | Quit attempt 2016–20 % | Quit attempt 2021–25 % (95% CI) | Quit ratio 2021–25 % |
| --- | --- | --- | --- | --- |
| Polk County | 12.7 (12.8) | 51.7 | 46.6 (40.5–52.8) | 66.0 |
| Nearby counties | 10.6 (11.3) | 52.0 | 47.8 (40.6–55.2) | 68.6 |
| Other metro counties | 13.1 (13.7) | 53.6 | 46.3 (42.4–50.3) | 65.9 |
| Iowa overall | 13.5 (14.3) | 52.2 | 46.3 (44.2–48.3) | 64.9 |

- **Smoking:** Polk 19.5% (2011–13) to 11.9% (2023–25); −0.62 points/year (95% CI −0.80 to −0.43). No trend difference
  from known other Iowa counties detected (−0.11 points/year, 95% CI −0.31 to 0.09). Polk 2.1 points above nearby
  counties in 2021–2025 (95% CI 0.4 to 3.8).
- **Quit attempts:** Polk within 1 point of known other counties in 2021–2025 (+0.8, 95% CI −5.8 to 7.4).
- **Smoking disparities in Polk, 2021–2025:**
  - Black 21.7% vs White 12.5% (gap 9.2 points, 95% CI 2.5 to 16.0). The widening is not supported (p = 0.28, q = 0.44).
  - Income: 27.8% under $25k vs 7.4% at $75k+.
  - Education: the gap narrowed 31.2 → 19.8 points (p = 0.045, q = 0.16; exploratory).
  - Age: the shift into middle age holds after adjustment (q = 0.004).
- **Quit-attempt disparities:** small differences and sparse cells.
  - Frequent mental distress: 40.6% vs 49.8% (gap −9.2, 95% CI −22.3 to 3.9).

## Code changes (this folder)

| Change in `brfss_polk.py` / notebook | Why |
| --- | --- |
| `QUIT_SOURCE`, `QUIT_VERSIONS`, `quit_weights()`, `quit_frame()` | Full 2011–2025 quit series. Version weights 2022/2024, combined-version weight 2023; respondents not asked leave the design |
| `segmented_trend()`, Table 5q | Pre-2021 slope, 2021 level shift, post-2021 slope; single line shown for comparison |
| `polk_reference()`, `county_validation()`, Tables A3 | Text-based county assignment validated against `_LLCPM13` |
| `assign_county(rule="conservative")` | audit_v2 rule as a sensitivity |
| `LONELY_PSU = "adjust"` | Lone-PSU strata centred at the grand mean; "certainty" kept as a sensitivity |
| Kish effective n in `domain_mean()` / `flag()`; `bh()` | Reliability flags; BH q-values for gap tests |
| `find_root()` in the notebook | Works in Colab or locally whatever the folder is named |
| Tables 11 / 11b | County rules, weights, lone PSUs, breakoff reweighting, complete interviews only |
| Tables A4–A5 | `samplics` match to six decimals (incl. 2022–2024 version-weighted quit estimates); statewide smoking matches published 2015 (18.1%) and 2018 (16.6%) figures |

**Reproduce:** open `audit_v3/polk_brfss_analysis_v3.ipynb` in Colab and *Run all* (about one minute). Outputs: 25 CSV
tables and 6 figures in `audit_v3/outputs/`.
