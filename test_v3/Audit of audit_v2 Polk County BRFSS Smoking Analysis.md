# Audit of audit\_v2: Polk County BRFSS Smoking Analysis

Nov 30, 2026 · @Jason Semprini

## Verdict

I agree with most of audit\_v2, including its most important correction. Iowa kept asking the cigarette quit-attempt question in 2021–2025, and my original report was wrong to say it stopped. I reproduced the audit's key numbers to the decimal. I disagree on one method choice and one interpretation, and I add three checks the audit did not make. None of them changes the smoking findings. One changes how the extended quit-attempt series should be read.

| Topic | audit\_v2 position | My verdict | Effect on results |
| --- | --- | --- | --- |
| Quit attempts 2021–2025 (A1) | Recover from `SATQ21`, `SACUQ2`, `SATQ1` | **Agree.** The wording is identical to `STOPSMK2` in every questionnaire | Adds five years. Polk 2021–2025: 46.6% (95% CI 40.5–52.8) |
| Version weights 2022/2024 (A2) | `_LCPWTV1`, `_LCPWTV2` | **Agree**, with a 2023 refinement (new issue 3) | Under 1 point |
| Trend across 2021 | Single linear decline: −0.76 points/year statewide; Polk −8.6 points from 2011–13 to 2023–25 | **Disagree.** The series steps down 6.4 points at 2021, when the item moved, and is roughly flat after | Cross-2021 declines should not be read as a trend |
| County rule (A3) | Conservative rule; accuracy "cannot be measured" | **Partly disagree.** It can be measured for Polk with `_LLCPM13`, and the original rule is at least as accurate | Polk smoking 12.7% under every rule |
| Missing quit answers (A12) | Mechanism not established; worst-case bounds | **Refine.** Over 95% are interviews that ended before the state-added section; reweighting moves estimates under 0.1 point | Bounds overstate the uncertainty |
| A4–A11 | Lone PSUs, paths, weight wording, interpretation, multiplicity, precision | **Agree** | Wording and code fixes; estimates unchanged |

The corrected analysis (v3) adopts every audit\_v2 correction except the stricter county rule, models the 2021 break, and adds the validation checks below.

## Finding-by-finding review

Each audit\_v2 finding was checked against the raw files, codebooks and questionnaires in the repository, not against the audit's own code.

| Finding | My verdict | Evidence I checked |
| --- | --- | --- |
| A1. Post-2020 quit attempts omitted | **Agree** (my error) | The 2021, 2022, 2023, 2024 and 2025 questionnaires ask the `STOPSMK2` wording verbatim (the 2021 and 2022 pages even print `STOPSMK2` beside it). It is asked of current smokers, with 831–1,157 valid answers a year statewide (458–518 in the split-form years). My search of the codebooks missed these state-added items. |
| A2. Version weights for split forms | **Agree** | Every 2022 answer is on version 1 (`QSTVER` 11/21) and every 2024 answer on version 2 (12/22). See new issue 3 for 2023. |
| A3. County accuracy overstated | **Partly agree** | Right that 99.74% region agreement is not county accuracy, and that ambiguous aliases were resolved by list order. Wrong that accuracy cannot be measured, and the stricter rule is not more accurate for Polk (new issue 2). |
| A4. Lone-PSU strata dropped silently | **Agree** | Five strata with one PSU (one each in 2021 and 2022, three in 2024). Centering them changes standard errors by under 0.01 points. |
| A5. Notebook path broken | **Agree** | The notebook hard-coded `analysis/`; the files were committed under `test_v1/`. |
| A6. Weight description too strong | **Agree** | Every codebook from 2013 lists county raking margins (`_LLCPM13`–`_LLCPM16`). My statement that weights were raked only at the state level was wrong. Polk is its own raking cell, which supports direct Polk estimates. |
| A7. Quit ratio is not quit success | **Agree** | It is a stock measure shaped by initiation, age, mortality and migration. My "far fewer succeed" and "staying quit is the clearest gap" claims went beyond the data. |
| A8. Non-significance is not equality | **Agree** | "No different" should read "no difference detected", and the Black estimate cannot show that no decline occurred. |
| A9. Multiplicity | **Agree** | Education gap change: p = 0.045, BH q = 0.158 in my v3 run (q = 0.138 in the audit's). Exploratory evidence of narrowing, not confirmed. |
| A10. "Parallel pre-trends" claim | **Agree** | The full-series interaction is not a pre-treatment test for any defined exposure. |
| A11. Precision of menthol estimate | **Agree** | Black smokers, 2023: n = 60, Kish effective n = 23.1. Statewide context only. |
| A12. Missing data | **Agree, with a refinement** | Response fell from 99%+ to 90–95% after 2020. The cause is identifiable (new issue 4). |

The audit's reproduction of my 17 original tables, its source hashing, and its `samplics` cross-checks are sound. I reproduced its corrected Polk estimate exactly when I used its choices: 46.8% under the original county rule with `_LLCPWT` in 2023, and 45.8–46.0% under its county rule.

## New issues the audit missed

### 1. The quit-attempt series breaks at 2021

Statewide quit attempts drop 6.4 points between 2020 and 2021 and then edge up. The audit's single straight line turns that one-time step into a steady decline.

&#91;embedded content: Iowa BRFSS 2011–2025, all respondents; STOPSMK2 2011–2020, state-added items 2021–2025 with version weights. audit\_v3 table3 and table5q\]

The step coincides with three changes at once:

- The item moved from the CDC core, right after the smoking questions, to a state-added section late in the interview.
- It was split across questionnaire forms in 2022 and 2024.
- It was the first pandemic-era state-added fielding.

These data cannot separate a real drop from a measurement effect. The step is not explained by who finished the interview: it is −5.9 points (p = 0.005) among complete interviews only, and −6.2 after breakoff reweighting. Polk shows a similar but imprecise step (−4.4 points, 95% CI −16.6 to 7.8). So the audit's statements that statewide attempts fell 7.6 points, and Polk's 8.6, from 2011–13 to 2023–25 should be read as "lower after the 2021 change", not as a trend. Comparisons within a period, and between groups or areas in the same period, are unaffected.

### 2. County accuracy can be measured for Polk

`_LLCPM13`, the "counties" raking margin, places Polk in its own category in every year from 2013. The state builds it from its own county code, independently of the typed county name. Using it as the reference for 2013–2025:

| Text rule | Polk respondents | Sensitivity | Positive predictive value | False positives | True Polk lost to "unassigned" |
| --- | --- | --- | --- | --- | --- |
| Original / v3 (permissive) | 12,847 | 95.4% | 99.80% | 26 | 605 |
| audit\_v2 (conservative) | 12,750 | 94.8% | 99.87% | 17 | 695 |

- **The stricter rule trades accuracy the wrong way.** It removed 9 false positives but dropped 88 respondents who really are in Polk ("urbandale", "grimes", "clive", "pulk"). So v3 keeps the original rule and reports the conservative one as a sensitivity.
- **The audit's agreement figure is not informative.** Its 99.95% "agreement" counts the thousands of correctly excluded non-Polk respondents.
- **Other counties check out too.** The same margin isolates Linn, Black Hawk, Woodbury and Marshall in some years, with predictive values of 99–100% under both rules.

### 3. The 2023 item was not asked on every questionnaire

In 2023 the item ran on versions 1 and 2 but not on the single-version cell questionnaire (`QSTVER` 20, 34 smokers). The audit weighted 2023 with `_LLCPWT` and counted those 34 as nonrespondents, so its 2023 response rate (92.3%) is really 95.1% among smokers who were asked. v3 uses the CDC combined-version weight instead. Polk 2021–2025 moves from 46.8% to 46.6%.

### 4. Missing post-2020 answers come from early interview endings

Of the 369 eligible smokers with no answer in 2021–2025, 358 (97%) are partial-complete interviews (`DISPCODE` 1200). These interviews ended before the state-added section; the respondents did not refuse the item. Reweighting the answers that did come in by year, age, sex and education to cover those early endings changes Polk 2021–2025 from 46.58% to 46.57%, and Iowa from 46.3% to 46.3%. The audit's worst-case bounds (41.0–51.9% for Polk) are valid but far wider than this mechanism suggests.

## Corrected v3 results

The smoking findings stand. The quit-attempt series now covers 2011–2025, and within each period Polk shows no detectable difference from its comparison areas.

| Area, pooled 2021–2025 | Current smoking % (age-adjusted) | Quit attempt 2016–2020 % | Quit attempt 2021–2025 % (95% CI) | Quit ratio % |
| --- | --- | --- | --- | --- |
| Polk County | 12.7 (12.8) | 51.7 | 46.6 (40.5–52.8) | 66.0 |
| Nearby counties | 10.6 (11.3) | 52.0 | 47.8 (40.6–55.2) | 68.6 |
| Other metro counties | 13.1 (13.7) | 53.6 | 46.3 (42.4–50.3) | 65.9 |
| Iowa overall | 13.5 (14.3) | 52.2 | 46.3 (44.2–48.3) | 64.9 |

- **Smoking.** Polk fell from 19.5% (2011–13) to 11.9% (2023–25), −0.62 points a year (95% CI −0.80 to −0.43). No difference from known other Iowa counties was detected (−0.11 points/year, 95% CI −0.31 to 0.09). Polk remained 2.1 points above the nearby counties in 2021–2025 (95% CI 0.4 to 3.8).
- **Quit attempts.** Polk was within 1 point of the other counties in 2021–2025 (+0.8, 95% CI −5.8 to 7.4). Its own series is 53.9% (2011–15), 51.7% (2016–20) and 46.6% (2021–25). The last step spans the 2021 instrument change, so it is not evidence of a trend.
- **Disparities in smoking (Polk, 2021–2025).**
  - Black adults: 21.7%, versus 12.5% for White adults (gap 9.2 points, 95% CI 2.5 to 16.0). The widening from 3.3 points is not statistically supported (p = 0.28, q = 0.44).
  - Income: 27.8% under $25k versus 7.4% at $75k+.
  - Education: the gap narrowed from 31.2 to 19.8 points (p = 0.045, q = 0.16), which is exploratory.
  - Age: the shift of smoking into middle age survives adjustment (q = 0.004).
- **Disparities in quit attempts.** Groups differ little and estimates are sparse: most race and age cells have fewer than 50 smokers in 2021–2025. Polk smokers with frequent mental distress reported 40.6% versus 49.8% (gap −9.2, 95% CI −22.3 to 3.9).

The findings report has been revised to match these corrections.

## Code changes and how to reproduce

The corrected analysis is a new folder, `audit_v3/`, alongside `test_v1/` and `audit_v2/`; nothing existing is overwritten. It runs end to end in about one minute in Colab.

| Change in `brfss_polk.py` / notebook | Why |
| --- | --- |
| `QUIT_SOURCE`, `QUIT_VERSIONS`, `quit_weights()`, `quit_frame()` | Full 2011–2025 quit series. Version weights in 2022/2024, CDC combined-version weight in 2023; respondents not asked leave the design. |
| `segmented_trend()` and Table 5q | Pre-2021 slope, 2021 level shift and post-2021 slope, with the single straight line shown for comparison |
| `polk_reference()`, `county_validation()`, Tables A3 | Sensitivity and predictive value of text-based county assignment against `_LLCPM13` |
| `assign_county(rule="conservative")` | Reproduces the audit\_v2 rule as a sensitivity |
| `LONELY_PSU = "adjust"` | Lone-PSU strata centred at the grand mean; "certainty" kept as a sensitivity |
| Kish effective n in `domain_mean()` and `flag()`; `bh()` | Reliability flags and BH q-values for gap tests |
| `find_root()` in the notebook | Works whatever the folder is named, in Colab or locally |
| Sensitivity Table 11 / 11b | County rules, weights, lone PSUs, breakoff reweighting, complete interviews only |
| Validation Tables A4–A5 | `samplics` match to six decimals (including 2022–2024 version-weighted quit estimates). Statewide smoking matches published 2015 (18.1%) and 2018 (16.6%) figures. |

**To reproduce:** open `audit_v3/polk_brfss_analysis_v3.ipynb` in Colab and choose *Run all*. Outputs (25 CSV tables, 6 figures) are written to `audit_v3/outputs/`. `audit_v3/AUDIT_REPORT.md` is a text copy of this review for the repository.
