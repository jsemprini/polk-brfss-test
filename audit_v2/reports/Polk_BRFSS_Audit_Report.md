# Audit of the Polk County BRFSS smoking analysis

Computational reproduction and methodological review | November 30 2026

Verdict: the prior numerical outputs reproduce, but the report requires major corrections. The strongest finding, a substantial decline in Polk cigarette smoking, remains. The main defect is the omitted 2021-2025 quit-attempt data. Several conclusions also confuse absence of statistical evidence with equality or interpret cross-sectional prevalence as cessation success.

| Original result table | Rows | Reproduced |
| --- | --- | --- |
| table10_polk_smoker_profile_2021_2025 | 23 | Yes |
| table10b_menthol_2023 | 5 | Yes |
| table11_sensitivity | 9 | Yes |
| table1_study_population | 23 | Yes |
| table2_smoking_annual | 60 | Yes |
| table3_quit_attempt_annual | 40 | Yes |
| table4_quit_ratio_annual | 60 | Yes |
| table5_trend_tests | 15 | Yes |
| table5b_polk_vs_rest_by_period | 8 | Yes |
| table5c_smoking_period_crude_and_age_adjusted | 15 | Yes |
| table6_polk_smoking_by_subgroup | 69 | Yes |
| table6b_polk_smoking_by_subgroup_age_adjusted | 69 | Yes |
| table7_polk_quit_attempt_by_subgroup | 46 | Yes |
| table8_polk_quit_ratio_by_subgroup | 69 | Yes |
| table9_polk_disparity_gaps | 21 | Yes |
| tableA1_county_text_crosswalk | 4395 | Yes |
| tableA2_respondents_by_geography_year | 15 | Yes |

All 17 tables match at rtol 1e-10 and atol 1e-12. Largest observed numerical difference: 3.6e-14. No original data, code or report was overwritten. Only the original notebook filesystem setup was adapted for the reproduction.

This distinction matters: exact reproduction verifies that the committed outputs follow from the code. It cannot verify that the code selected all relevant variables, that county assignments are correct, or that the report interprets the estimates appropriately.

# Critical omission of state added quit attempt data

Finding A1  High materiality  Confirmed and corrected

The original helper restricts QUIT_ATTEMPT_YEARS to 2011-2020 and explicitly sets quit_attempt to missing after 2020. Its input column list omits SATQ21, SACUQ2 and the relevant meaning of SATQ1 in 2025. The original report then states that Iowa stopped fielding quit attempts. That conclusion is contradicted by the questionnaires and populated state-added variables.

| Years | Correct field | Correct weight | Evidence |
| --- | --- | --- | --- |
| 2011-2020 | STOPSMK2 | _LLCPWT | 2011-2020 core |
| 2021 | SATQ21 | _LLCPWT | 2021 p 16 |
| 2022 | SACUQ2 | _LCPWTV1 | 2022 p 21 Form A |
| 2023 | SACUQ2 | _LLCPWT | 2023 p 12 both forms |
| 2024 | SACUQ2 | _LCPWTV2 | 2024 p 23 Form B |
| 2025 | SATQ1 | _LLCPWT | 2025 p 19 |

| Year | Usable Iowa responses | Eligible-smoker response % |
| --- | --- | --- |
| 2021 | 1157 | 89.6 |
| 2022 | 518 | 91.0 |
| 2023 | 1055 | 92.3 |
| 2024 | 458 | 92.7 |
| 2025 | 831 | 89.9 |

Finding A2  High materiality for the corrected analysis  Version weights required

The 2022 cigarette-use item is on Form A; the 2024 tobacco item is on Form B. The observed responses fall entirely within _LCPWTV1 and _LCPWTV2 eligibility, respectively. Using _LLCPWT for a split-form item does not apply the released form-specific calibration. The corrected design retains all records in the eligible form before estimating smokers as a domain. In 2023 the item spans both forms and uses _LLCPWT.

Corrected Polk quit attempts are 46.0% in 2021-2025 (95% CI 39.9 to 52.2). The statewide 2011-2013 to 2023-2025 decline is 7.6 points. A recommendation to restore the question is therefore inappropriate; improve continuity, version documentation, response completion and sample precision instead.

Evidence paths and exact PDF page numbers are in questionnaire_evidence.csv. Variable availability and valid counts are in source_inventory.csv. Quit_weight_sensitivity.csv quantifies the effect of the weight choice on the same eligible sample.

# County assignment inference and reproducibility issues

## A3 County accuracy is overstated

The original crosswalk returns the first region-consistent fuzzy or alias candidate, even if several candidates share the region. For example, aliases for cities spanning Polk and Dallas can match both counties within the same region. A low fuzzy threshold applied to both counties and city aliases also permits weak matches. The reported 99.74% region agreement is reproducible, but it is not a county accuracy rate: regions contain multiple counties and the county-region mapping was learned from the same exact-name sample.

Correction: leave ambiguous candidates unassigned, use unique higher-threshold county-name matches, preserve an auditable crosswalk, and compare alternative rules. Coverage falls from 95.5% to 92.3%; Polk membership changes from 14,569 to 14,468. Higher precision is intended but cannot be measured without a reference county identifier. The main Polk smoking conclusion changes little.

## A4 Lone PSU strata silently contribute no variance

The original _var_from_scores function drops strata with one PSU. There are five such full-sample strata, without evidence that these are certainty units. The corrected estimator centers lone-PSU scores and shows certainty handling as a sensitivity. The largest observed annual SE difference is 0.0005 percentage points; this flaw has little numerical impact here but should not be silent.

## A5 Public notebook paths are broken

The committed notebook and README point to analysis/, but the files are under test_v1/. A fresh Colab clone tries to change into a directory that does not exist. The audit supplies a new notebook with root detection, an existing audit_v2 path, explicit dependencies, source hash checks and executable result validation. The original table reproduction used a path adapter and therefore does not certify that the old Colab link works as written.

## A6 Weight and geography descriptions need correction

The final weights are raking-derived, but the codebooks include county-related margins with changing categories. The region coding also changes in 2025. It is too strong to describe the design as having no relevant changes inside the series or to describe every weight as exclusively state-calibrated. The selected metro county list is an analyst-defined comparator, not an exhaustive Iowa metro classification. These qualifications do not invalidate use of the supplied annual weights.

Original crosswalk logic: test_v1/brfss_polk.py, assign_county and _candidates. Original variance logic: _var_from_scores. Original paths: notebook setup and README Colab link. Corrected sensitivity tables preserve the consequences of each change.

# Interpretation and inferential issues

## A7 Former smoker share does not measure cessation success

Statements that fewer Black smokers succeed or that staying quit is the clearest mechanism are not identified by these data. Former/ever smoking is a prevalence stock among surviving residents. It mixes initiation, age and cohort, cessation, mortality and migration. Quit attempts are conditioned on currently smoking and exclude successful recent quitters. Cross-sectional attempt and former-smoker rates cannot estimate a probability of success.

## A8 Nonsignificance does not establish equality or no change

The report says the Polk pace was no different, that attempts did not change, and that there was no quitting gap. The tests fail to detect some differences; they do not establish equivalence. Likewise, a nearly unchanged Black smoking point estimate with wide intervals cannot establish that the decline skipped Black adults. Corrected text reports estimates, intervals and the limits of precision.

## A9 Exploratory multiplicity changes the education claim

The original education gap-change result is marginally significant without adjustment. With conservative county matching it has p=0.039, but BH q=0.138 among seven smoking gap-change tests. The corrected report describes possible narrowing, not a confirmed improvement. Recent income, education and Black-White smoking differences remain detectable in this exploratory test family. Changes in relative ratios were not separately tested and should not be described as statistically demonstrated.

## A10 Full series trends cannot validate a future causal design

The original future-work section says parallel pre-trends were found, although it analyzes the full series without a defined intervention or pre-treatment window. A nonsignificant group-by-year interaction is neither a parallel-trends diagnostic for a specified exposure nor proof of the identifying assumption. Binary adoption methods also do not automatically identify a continuous-dose effect. Future work needs a separate exposure-specific design and inference suitable for the number of treated counties.

## A11 Precision and targeting claims need restraint

Race-specific quit estimates are sparse, and a large raw n can hide a small effective n. The new tables add events, Kish effective n, intervals and explicit flags. The statewide Black menthol estimate is based on n=60 and effective n about 23; it is contextual, not a Polk estimate. Direct weighted smoker counts depend on uncertain county membership and should not be treated as validated county population totals. Interventions are proposed for assessment, not claimed effective from these data.

## A12 Missingness and nominal income limit comparisons

Quit response completion is substantially lower after 2020, and county nonassignment varies over time. Complete-case estimates may change with selection. The corrected report adds missingness tables and worst-case quit-response bounds. Nominal income brackets and broad combined race categories also limit temporal and subgroup interpretation. These limitations remain after the computational corrections.

# Confirmed findings and impact of correction

| Finding | Audit conclusion |
| --- | --- |
| 15 annual files and 124819 Iowa respondents | Confirmed; source hashes retained and annual IDs checked |
| Current smoking recode from _SMOKER3 | Confirmed against _RFSMOK3 in all jointly valid records |
| Taylor domain means and standard errors | Original formulas reproduce and match independent package checks |
| Full design retained for subgroup estimates | Confirmed for the original helper and retained in corrected analysis |
| Within year county region lookup | Confirmed; correctly allows the region recoding in 2025 |
| Smoking decline in Polk | Confirmed under multiple county assignment rules |
| Recent socioeconomic and racial smoking gaps | Broad descriptive pattern confirmed with uncertainty |
| Quit attempts unavailable after 2020 | Incorrect; all five later years recovered |
| Significant narrowing of education gap | Does not pass the specified multiplicity adjustment |
| Quitting success or policy mechanisms identified | Unsupported; corrected interpretation is descriptive |

## Numerical impact on the recent Polk estimates

| County crosswalk | Smoking 2021-2025 % | Quit attempts 2021-2025 % |
| --- | --- | --- |
| Original crosswalk | 12.7 | 46.8 |
| Conservative primary | 12.7 | 46.0 |
| Exact names only | 12.7 | 46.2 |
| County raking proxy | 12.9 | 46.1 |

The original crosswalk row uses newly recovered quit responses with the correct weights; the original published analysis supplied no 2021-2025 quit estimate. Small changes in smoking follow from more conservative county membership.

## What remains unresolved

The repository does not supply a gold-standard restricted county code, a nonresponse validation study, externally validated county population totals, or an intervention exposure suitable for causal identification. The corrected analysis cannot resolve these gaps. It provides transparent direct estimates and sensitivity analyses rather than certifying every county assignment or proposing causal conclusions.

## Audit trail and deliverables

The new workflow is additive under audit_v2/. It includes a Colab notebook, analysis and report helpers, original-table reproduction, a pinned source manifest, recorded dependency versions, all result tables, figures in PNG/SVG/PDF, this audit, a corrected findings report and a one-page brief. The original test_v1 files are preserved. All data, questionnaires, codebooks and baseline results were obtained from the GitHub repository.

Repository: https://github.com/jsemprini/polk-brfss-test. Input snapshot: 9221552b25ce50c35b1688181a89643bb7953d43. Audit checks and original numerical comparisons are machine-readable. The audit is a review of this snapshot, not certification of the underlying survey response process.
