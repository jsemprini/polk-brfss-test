# Independent review of the test v3 BRFSS revisions

Verdict mostly agree with corrections still required | November 30 2026

The v3 revisions correctly preserve the recovered quit-attempt data and the split-form weights, add useful evidence on county classification, and improve interpretation of the 2021 interruption. All 25 committed result tables reproduce. I agree that my earlier conservative county choice lost reference-Polk respondents for little gain in predictive value. The permissive primary choice is defensible.

| Revision or claim | Review conclusion |
| --- | --- |
| 2011-2025 quit crosswalk and 2022/2024 weights | Agree and retain |
| 2023 combined-version weights | Retain; qualify why QSTVER 20 is excluded |
| Segmented trend around 2021 | Agree; add missing post-slope uncertainty |
| Flat on either side of 2021 | Not supported; pre-period decline is detectable and post-period uncertainty is wide |
| County validation and permissive rule | Agree conditionally on state reported-or-imputed classification |
| 97 percent of missing outcomes are partial interviews | Confirmed; does not establish exact stopping point or missing at random |
| Tiny calibration change narrows worst-case uncertainty | Disagree; requires unverified response assumptions |
| Folder-independent and working Colab badge | Badge is wrong; fallback does not pin the intended helper |

The revised primary numerical findings remain: recent Polk smoking 12.7%, quit attempts 46.6%, and persistent income, education and racial smoking disparities. The changes in audit_v4 address uncertainty, response assumptions, reproducibility and reporting. They do not overturn those estimates.

Reviewed snapshot: de6e5b25719af4708e397f38784e0fb55850f192. Sources: test_v3 code, notebook, tables.zip and audit documents; raw data, codebooks and questionnaires in the same GitHub repository. All prior folders are preserved.

# Trend interpretation and missing covariance

## Finding one add uncertainty for the post period slope

In test_v3/brfss_polk.py, segmented_trend sets the post_slope coefficient to the sum of two coefficients but explicitly fills its SE, p and interval with missing values. The slope_change_p subsequently reported in Table 5q tests the change in slope, not whether the post-period slope is zero. These hypotheses are different.

| Iowa model component | Estimate pp | 95% CI | p |
| --- | --- | --- | --- |
| Pre-2021 slope per year | -0.5 | -0.8 to -0.1 | 0.013 |
| 2021 fitted interruption | -6.4 | -10.3 to -2.4 | 0.002 |
| Post-2021 slope per year | 0.8 | -0.6 to 2.1 | 0.266 |
| Difference between slopes | 1.2 | -0.2 to 2.6 | 0.082 |

The corrected post-2021 slope has p=0.266, whereas the reported slope-change p is 0.082. Failure to reject either hypothesis does not establish a flat post-period trajectory. The pre-period slope is negative and detectable, so the summary that both periods are roughly flat is too strong.

## Finding two distinguish a fitted interruption from an annual change

The fitted Iowa step is -6.4 points with p=0.002. The observed 2020-to-2021 difference is -6.6 points with p=0.008. They answer different questions. The interruption compares 2021 with an extrapolated pre-period line.

I agree that a single full-series slope should not be presented as a steady within-regime behavioral decline. Nevertheless, the prior endpoint differences remain arithmetically valid descriptions of the recorded series. They should carry the questionnaire-comparability caveat rather than be declared invalid trends in every sense.

The timing of the 2021 step does not identify its cause. V3 appropriately notes that measurement, pandemic-era effects and real behavioral changes cannot be separated. Its stronger statement that within-period comparisons are unaffected also needs qualification: group-specific response or measurement effects can change those contrasts.

Correction: store the full coefficient covariance in svy_glm and calculate the post slope as a covariance-aware linear contrast. Outputs: table5q_quit_attempt_segmented_trend.csv, v4_segmented_components.csv and v4_observed_2020_2021_change.csv.

# County classification and 2023 questionnaire eligibility

## Finding three the county comparison is useful but conditional

| Text rule | Sensitivity % | PPV % | Reference FP | Reference FN |
| --- | --- | --- | --- | --- |
| Permissive | 95.43 | 99.80 | 26 | 614 |
| Conservative | 94.77 | 99.87 | 17 | 702 |

The 88 of 97 removals that are reference-Polk and the 9 reference errors reproduce exactly. This supports keeping the permissive rule as primary for the text-based domain. It does not mean that it is superior under every accuracy definition: the conservative rule has slightly higher PPV, while the permissive rule has higher sensitivity.

My earlier statement that accuracy cannot be measured was too broad. Conditional classification statistics can be calculated against the state raking field. V3's stronger language that these are verified true county residences also exceeds the evidence. The county code may be imputed, and the Polk raking category is identified empirically from the text anchors rather than from a public table labeling the numeric values.

## Finding four qualify the 2023 eligibility interpretation

Combined version weights are a defensible primary analysis for records assigned to versions 1 and 2. The codebook labels QSTVER 20 as the cell-phone single questionnaire, and SACUQ2 is blank for that category. However, all 34 current smokers in it have partial interviews; 238 of its 247 total interviews are partial. The repository does not establish that this classification is an independent assignment rather than partly a consequence of interview completion.

Therefore the change from 92.3% to 95.1% quit response completion is conditional on the chosen version frame. It should not be described as a demonstrated correction of all misclassified nonresponse. V4 retains v3 weighting, reports the observed disposition pattern and adds the full-sample-weight alternative with QSTVER 20 included in missingness accounting.

The pooled Polk estimate changes little under that alternative. This stability is useful, but it does not reveal why the single-version category was recorded. Additional state administration or interview routing documentation would resolve that remaining uncertainty.

Evidence: code/IA23CODE_LLCP.docx, QSTVER frequency table; test_v3/brfss_polk.py, quit_weights and polk_reference. Additional outputs: v4_county_tradeoff.csv, v4_2023_version_disposition.csv and v4_2023_eligibility_sensitivity.csv.

# Nonresponse evidence and limits of reweighting

## Finding five the completion pattern is real but the inference is too strong

The count of 358 partial interviews among 369 missing binary quit outcomes reproduces: 97.0%. The other 11 outcomes comprise eight explicit do-not-know or refused responses and three blanks in complete interviews. This is strong evidence that completion status matters. It is not a direct record of the exact last question reached.

Three 2021 partial nonrespondents already answered the earlier state-added SATQ1 tobacco question. Thus not every missing quit outcome can be described as an interview ending before the entire state-added section. More importantly, knowing why a response is absent does not identify the unobserved answer or establish the missing-at-random assumption.

| Recent Polk quantity | Estimate |
| --- | --- |
| Observed-response prevalence | 46.58% |
| Cell-reweighted prevalence | 46.57% |
| Cell-reweighted minus observed | -0.0024 pp |
| If missing odds are half observed odds | 44.8% |
| If missing odds are double observed odds | 48.5% |
| Unrestricted missing-outcome range | 41.4% to 52.5% |

The very small calibration change is confirmed for Polk and Iowa. It establishes robustness to that specific response model. It does not narrow the unrestricted bounds, and plausible alternative missing-outcome assumptions move the result by more than 0.1 point. These scenario estimates are not asserted to be true and are not sampling confidence intervals.

## Finding six include estimated response factors in the variance

V3 treats response-cell factors as fixed when calculating its sensitivity SE. The factor-inclusive linearized Polk SE is 3.132 points, compared with 3.167 under fixed factors. This small numerical correction is retained for methodological completeness. Three numerical derivatives validate the new score, and a zero-response statewide cell is explicitly reported.

Outputs: v4_missing_response_reasons.csv, v4_nonresponse_scenarios.csv, v4_response_calibration.csv and v4_calibration_derivative_checks.csv. An observed completion pattern does not supply the missing-outcome assumption required for a narrower identification region.

# Execution reporting and audit closure

## Finding seven fix the published path rather than infer a helper

The v3 badge and reproduction instructions point to audit_v3/polk_brfss_analysis_v3.ipynb, while the uploaded file is under test_v3. The audit_v3 target is absent. The fallback sorts helper candidates only by whether their parent is named audit_v3; with that folder absent, it does not prefer test_v3 over test_v1. In this checkout it happened to choose test_v3. That success is not a guarantee of the intended helper in a different checkout or kernel.

V4 names audit_v4/brfss_v4.py explicitly, checks the imported path and fixes the Colab badge. It never writes into earlier source folders. The original independent-package checks are numerically sound, but v3 catches every validation exception and allows execution to continue. V4 makes those checks mandatory.

## Verified and delivered

| Check | Outcome |
| --- | --- |
| Committed v3 CSV tables | 25 reproduced within numerical tolerance |
| Independent package means and SEs | 6 matched, including split-form years |
| Independent annual quit score calculations | 15 matched |
| New response-calibration derivatives | 3 passed |
| Post-period slope uncertainty | Full covariance contrast supplied |
| Source protection | Pinned file hashes checked; previous folders preserved |
| Report scope | Findings, technical appendix, audit and one-page brief supplied |

The source test_v3 package contains the audit-of-audit narrative and results, rather than a separate corrected findings report and brief. V4 supplies those standalone deliverables. The two smoking benchmark comparisons in the package also reproduce, but this GitHub-only review does not claim fresh external verification of the cited publications.

Overall decision: retain the v3 core estimates and most revisions. Correct post-period uncertainty, response assumptions, reference-classification wording and paths before treating the package as final. No additional causal conclusions are justified.

All new files are under audit_v4. Earlier versions remain available for comparison. Input snapshot de6e5b25719af4708e397f38784e0fb55850f192.
