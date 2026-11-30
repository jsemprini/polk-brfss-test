# final_v5: Smoking and quit attempts in Polk County, Iowa (BRFSS 2011–2025)

The final analysis package. Sections 1–11 reproduce the v3 analysis unchanged. audit_v4 confirmed those
estimates, and every v3 output table is identical here. Sections 12–15 are new.

| Notebook section | What it does | Main outputs |
|---|---|---|
| 1–11 | v3 analysis: county assignment and validation, harmonisation, annual and period estimates, trends, subgroup disparities, smoker profile, sensitivity analyses, `samplics` check | `table0`–`table11`, `tableA1`–`tableA4`, `fig1`–`fig6` |
| 12 | Benchmarks: Iowa BRFSS briefs 2022/2023 (every subgroup), other published state values, NCI model-based county estimates 2021–2023 (both sexes, men, women) | `tableA5`, `table12`–`table12e`, `fig7` |
| 13 | Sex-specific trends: annual smoking by sex, period estimates, slopes, male–female gap, quit attempts and quit ratio by sex | `table13`–`table13e`, `fig8`, `fig9` |
| 14 | Sample size needed for sex × income / education / race in Polk (counts and planning calculations only, no intersectional estimates) | `table14`, `table14b`, `fig10` |
| 15 | Targeting matrix: high rate, slow decline, low quit attempts, share of smokers (thresholds editable at the top of the cell) | `table15`, `fig11` |

## How to run

* **Colab:** open `polk_brfss_analysis_v5.ipynb` from GitHub in Colab (badge at the top of the notebook) and choose
  *Run all*. The first cell clones the repository.
* **Locally:** from inside this folder, `jupyter nbconvert --to notebook --execute polk_brfss_analysis_v5.ipynb`
  (Python 3.10+, numpy, pandas, scipy, matplotlib; `samplics` is optional and installed on the fly for the check
  in Section 11).

The notebook finds the repository's `data/` folder by walking up from where it runs. It finds this folder by looking
for `brfss_polk.py` next to `reference/nci_sae_county_2021_2023.csv`, so the folder can be renamed. Runtime is about
one minute. Outputs are written to `outputs/tables/` and `outputs/figures/`.

## Files

* `polk_brfss_analysis_v5.ipynb`: the notebook, executed with outputs.
* `polk_brfss_analysis_v5.py`: the same notebook as a plain percent-format script, for diffs.
* `brfss_polk.py`: every estimator (Taylor linearisation, domain estimation, age adjustment, survey GLM,
  segmented trend, county assignment). v5 adds `county_direct`, `kish_deff`, `n_for_halfwidth`, `n_for_rse`,
  `n_two_prop` and `mask`, and keeps `_AGEG5YR` for the brief comparisons.
* `reference/nci_sae_county_2021_2023.csv`: NCI State Cancer Profiles model-based current-smoking estimates for
  all 99 Iowa counties, 2021–2023, for both sexes, men and women (297 rows), retrieved 30 Nov 2026.
  **To add other NCI periods** (e.g. 2011–2013 from sae.cancer.gov), append rows with `period` written as
  `2011-2013` and the same columns. Section 12 loops over every period in the file.
* `outputs/`: tables (CSV) and figures (PNG) from the executed run.

## Notes

* NCI's sex-specific county values are internally inconsistent: in 20 of 99 counties the both-sexes value falls
  outside the male–female range. For Polk they also reverse the direct male–female pattern. They are kept in the
  reference file but not used as a benchmark (Section 12c).
* The 2023 quit-attempt estimate uses combined questionnaire-version weights (46.8%). The state brief's 47.2% is
  reproduced exactly with `_LLCPWT` (Section 12a).
