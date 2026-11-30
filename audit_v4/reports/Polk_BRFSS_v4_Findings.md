# Polk County smoking and quit attempts corrected findings

Iowa BRFSS 2011 to 2025 | Version 4 | November 30 2026

The v3 revisions substantially improve the analysis. All 25 committed v3 result tables reproduce. The revised quit-attempt fields and 2022/2024 version weights are retained, as is the permissive county rule as the primary text-based definition. The central smoking and recent quit-attempt estimates remain unchanged.

Polk cigarette smoking fell from 19.5% in 2011-2013 to 11.9% in 2023-2025. Current smoking and quit-attempt measures remain different outcomes: the latter is measured among people who still smoke and excludes successful recent quitters.

| 2021-2025 area | Smoking % and 95% CI | Quit attempts % and 95% CI |
| --- | --- | --- |
| Polk | 12.7 (11.6 to 14.0) | 46.6 (40.5 to 52.8) |
| Nearby | 10.6 (9.5 to 11.9) | 47.8 (40.6 to 55.2) |
| Selected other metros | 13.1 (12.3 to 13.8) | 46.3 (42.4 to 50.3) |
| Iowa | 13.5 (13.1 to 13.9) | 46.3 (44.2 to 48.3) |

## How to read the extended quit attempt series

Iowa shows a fitted 2021 level shift of -6.4 percentage points (95% CI -10.3 to -2.4), coinciding with the move to a state-added section. The cause cannot be separated from pandemic-era or other real changes. The post-2021 slope is 0.8 points per year (95% CI -0.6 to 2.1); the data do not establish a flat trajectory.

Polk quit attempts were 46.6% in 2021-2025 (95% CI 40.5 to 52.8). Response-cell reweighting changes that point estimate negligibly, but relies on assumptions about missing outcomes. Neither that sensitivity nor interview disposition codes rule out selection bias.

Source: https://github.com/jsemprini/polk-brfss-test at snapshot de6e5b25719af4708e397f38784e0fb55850f192. All outputs are in audit_v4. This report uses repeated cross sections, not individual follow-up. Selected comparison counties are listed in the appendix.

# Quit attempt trends across the 2021 change

![Figure](../outputs/figures/fig7_segmented_quit.png)

| Area | Model component | Estimate and 95% CI | p |
| --- | --- | --- | --- |
| Iowa | 2011-2020 slope pp/year | -0.5 (-0.8 to -0.1) | 0.013 |
| Iowa | 2021 fitted level shift pp | -6.4 (-10.3 to -2.4) | 0.002 |
| Iowa | 2021-2025 slope pp/year | 0.8 (-0.6 to 2.1) | 0.266 |
| Polk | 2011-2020 slope pp/year | -0.4 (-1.5 to 0.7) | 0.492 |
| Polk | 2021 fitted level shift pp | -4.4 (-16.6 to 7.8) | 0.477 |
| Polk | 2021-2025 slope pp/year | 0.1 (-3.9 to 4.1) | 0.951 |

The pre-2021 statewide slope is -0.5 points per year (95% CI -0.8 to -0.1; p=0.013). Thus the series is not demonstrably flat on both sides of the interruption. Polk slopes and its fitted step are substantially less precise.

The step coefficient compares the post-period intercept with an extrapolation of the fitted pre-period line at 2021. It is not an estimate of the effect of moving the question, nor is it the raw adjacent-year change. The latter is calculated separately below.

| Observed 2020 to 2021 | Change pp | 95% CI | p |
| --- | --- | --- | --- |
| Polk | -3.8 | -19.1 to 11.5 | 0.625 |
| Iowa | -6.6 | -11.5 to -1.7 | 0.008 |

Segmented model: y = intercept + year slope + post2021 level term + post2021 times years since 2021. Alternative 2020 and 2022 interruptions are supplied as diagnostics, not as a search for the smallest p value. All intervals are conditional on the stated descriptive survey regression.

# Current smoking by geography and year

![Figure](../outputs/figures/fig1_smoking_trends.png)

| Year | Polk | Nearby | Selected metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 21.7 (18.2 to 25.6) | 19.3 (15.7 to 23.6) | 21.5 (19.4 to 23.8) | 20.4 (19.1 to 21.6) |
| 2012 | 18.5 (15.3 to 22.1) | 15.7 (12.3 to 19.8) | 19.0 (16.9 to 21.4) | 18.1 (17.0 to 19.3) |
| 2013 | 18.6 (15.2 to 22.5) | 18.2 (14.3 to 22.8) | 19.7 (17.4 to 22.2) | 19.5 (18.3 to 20.8) |
| 2014 | 19.4 (16.0 to 23.3) | 17.2 (13.6 to 21.4) | 17.3 (15.2 to 19.7) | 18.5 (17.3 to 19.7) |
| 2015 | 17.5 (13.6 to 22.1) | 12.9 (9.3 to 17.6) | 18.7 (16.0 to 21.6) | 18.1 (16.7 to 19.5) |
| 2016 | 17.6 (14.3 to 21.5) | 10.2 (7.7 to 13.5) | 17.5 (15.2 to 20.0) | 16.7 (15.6 to 18.0) |
| 2017 | 15.1 (12.5 to 18.1) | 11.8 (9.2 to 15.0) | 19.1 (17.1 to 21.4) | 17.1 (16.0 to 18.2) |
| 2018 | 16.5 (14.1 to 19.2) | 12.0 (9.8 to 14.7) | 16.7 (14.9 to 18.6) | 16.6 (15.7 to 17.5) |
| 2019 | 17.1 (14.7 to 19.8) | 13.7 (11.3 to 16.5) | 17.0 (15.3 to 18.9) | 16.4 (15.5 to 17.3) |
| 2020 | 17.2 (14.3 to 20.5) | 12.8 (10.2 to 15.9) | 14.2 (12.7 to 15.8) | 15.8 (14.9 to 16.7) |
| 2021 | 13.4 (10.9 to 16.4) | 11.1 (8.7 to 14.2) | 15.4 (13.6 to 17.3) | 14.6 (13.7 to 15.6) |
| 2022 | 14.5 (11.7 to 17.9) | 11.1 (8.4 to 14.6) | 14.2 (12.6 to 15.9) | 14.7 (13.8 to 15.8) |
| 2023 | 13.0 (10.5 to 16.0) | 10.6 (8.1 to 13.6) | 11.8 (10.2 to 13.6) | 13.7 (12.8 to 14.7) |
| 2024 | 10.7 (8.6 to 13.2) | 9.5 (7.2 to 12.3) | 13.2 (11.5 to 15.1) | 12.9 (12.0 to 13.8) |
| 2025 | 12.1 (9.9 to 14.8) | 10.8 (8.5 to 13.6) | 10.8 (9.4 to 12.4) | 11.7 (10.9 to 12.5) |

Weighted prevalence and nominal 95% logit intervals. Denominators, Kish effective sample sizes and flags are in table2_smoking_annual.csv. The raw percentages appear later.

Polk smoking declined by -7.6 points between the three-year endpoints (95% CI -10.1 to -5.1). Its average linear change was -0.62 points per year. Tests did not detect a difference from the known-other-county trend; this does not establish equal rates of decline.

The results are broadly robust to the text county rule and the state county-raking classification. Age standardization changes Polk little and raises the statewide estimate because of differences in age composition. No tobacco policy effect is identified by these descriptive comparisons.

# Smoking disparities within Polk County

| Group | 2011-2015 % and CI | 2021-2025 % and CI | Recent n |
| --- | --- | --- | --- |
| Black, non-Hispanic | 21.9 (14.8 to 31.1) | 21.7 (15.8 to 29.0) | 316 |
| White, non-Hispanic | 18.6 (16.9 to 20.4) | 12.5 (11.2 to 13.8) | 3681 |
| <$25k | 34.3 (29.6 to 39.2) | 27.8 (23.2 to 33.0) | 546 |
| $75k+ | 10.1 (8.2 to 12.5) | 7.4 (6.1 to 9.0) | 2003 |
| Less than high school | 37.7 (29.4 to 46.8) | 24.7 (18.6 to 31.9) | 287 |
| College graduate | 6.5 (5.2 to 8.1) | 4.9 (3.9 to 6.1) | 2052 |
| Poor mental health 14+ days | 36.1 (29.7 to 43.1) | 22.9 (19.4 to 26.8) | 741 |
| Poor mental health 0-13 days | 17.0 (15.4 to 18.8) | 10.9 (9.7 to 12.2) | 4121 |

The recent Black-White non-Hispanic gap was 9.2 points (95% CI 2.5 to 16.0). The estimated widening was 6.0 points, with an interval spanning zero; it is not confirmed. High prevalence in lower-income and less-educated groups remains a descriptive priority for local assessment.

| Smoking contrast | Recent gap pp | Change in gap pp and 95% CI | BH q |
| --- | --- | --- | --- |
| Black NH vs White NH | 9.2 | 6.0 (-4.8 to 16.7) | 0.444 |
| Hispanic vs White NH | -1.5 | -3.6 (-13.4 to 6.3) | 0.478 |
| <$25k vs $75k+ | 20.4 | -3.7 (-11.1 to 3.6) | 0.444 |
| <HS vs college | 19.8 | -11.4 (-22.5 to -0.2) | 0.158 |
| 14+ days vs 0-13 days | 12.0 | -7.1 (-15.0 to 0.8) | 0.186 |
| Male vs Female | 3.7 | -1.7 (-5.8 to 2.4) | 0.478 |
| 45-54 vs 18-24 | 11.4 | 14.4 (6.2 to 22.7) | 0.004 |

Gap changes compare 2011-2015 with 2021-2025. BH q adjusts seven exploratory smoking gap-change tests; confidence intervals remain nominal. NH means non-Hispanic.

The education-gap narrowing has unadjusted p=0.045 and BH q=0.158. It should be described as exploratory. Nominal income thresholds do not represent constant purchasing power across years. Sparse subgroup estimates and broad combined racial categories limit interpretation.

# Past year quit attempts by geography and year

![Figure](../outputs/figures/fig2_quit_attempt_trends.png)

| Year | Polk | Nearby | Selected metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 55.5 (45.7 to 64.9) | 56.2 (44.6 to 67.2) | 58.8 (52.9 to 64.5) | 54.8 (51.3 to 58.3) |
| 2012 | 58.6 (48.3 to 68.2) | 57.1 (44.3 to 69.0) | 59.5 (52.9 to 65.9) | 57.7 (54.1 to 61.2) |
| 2013 | 54.7 (43.7 to 65.3) | 57.5 (43.5 to 70.5) | 52.5 (45.6 to 59.4) | 52.7 (49.0 to 56.3) |
| 2014 | 50.3 (39.8 to 60.8) | 57.6 (45.1 to 69.2) | 54.2 (47.1 to 61.2) | 55.2 (51.6 to 58.8) |
| 2015 | 51.0 (37.6 to 64.2) | 54.7 (37.6 to 70.8)* | 59.8 (51.5 to 67.6) | 56.4 (52.1 to 60.7) |
| 2016 | 49.9 (38.7 to 61.1) | 52.7 (37.8 to 67.1)* | 55.7 (48.0 to 63.1) | 52.5 (48.5 to 56.5) |
| 2017 | 49.7 (39.7 to 59.7) | 61.2 (48.7 to 72.5) | 55.0 (48.7 to 61.1) | 52.7 (49.3 to 56.2) |
| 2018 | 52.4 (44.0 to 60.7) | 49.9 (39.2 to 60.6) | 50.9 (44.7 to 57.0) | 51.8 (48.8 to 54.9) |
| 2019 | 50.0 (41.7 to 58.3) | 46.1 (36.2 to 56.3) | 55.7 (49.9 to 61.4) | 51.6 (48.6 to 54.6) |
| 2020 | 56.5 (46.4 to 66.1) | 50.9 (39.1 to 62.6) | 50.0 (44.1 to 55.8) | 52.3 (49.2 to 55.5) |
| 2021 | 52.7 (41.2 to 63.9) | 57.1 (43.3 to 69.8)* | 41.7 (35.0 to 48.7) | 45.8 (42.1 to 49.5) |
| 2022 | 37.8 (23.8 to 54.3)* | 37.5 (19.0 to 60.5)* | 48.5 (39.3 to 57.8) | 43.8 (38.6 to 49.2) |
| 2023 | 46.0 (34.6 to 57.9) | 51.8 (38.5 to 64.9) | 49.0 (41.4 to 56.7) | 46.8 (43.0 to 50.6) |
| 2024 | 51.7 (35.0 to 68.0)* | 45.0 (25.4 to 66.3)* | 41.8 (31.5 to 52.8) | 47.3 (41.7 to 52.9) |
| 2025 | 46.2 (35.6 to 57.3) | 45.3 (32.8 to 58.4) | 52.6 (44.9 to 60.2) | 47.9 (44.0 to 51.8) |

Percent of current smokers with valid quit responses in the analysis frame. Asterisk denotes n or Kish effective n below 50, or RSE above 30%. These are analyst screening rules. Split-form samples are smaller in 2022 and 2024.

Cross-2021 endpoint differences remain valid descriptions of the recorded series, but cannot distinguish a real behavioral change from altered measurement or response. Same-period geographic and demographic contrasts also require comparable response and measurement; they are not automatically unaffected by the questionnaire transition.

The former-smoker share is provided separately in the result tables. It is a stock among surviving resident ever smokers, shaped by cessation, initiation, age and cohort, migration and mortality. It does not estimate the success rate of quit attempts.

# Nonresponse what the sensitivity analyses establish

Among the 369 missing post-2020 quit outcomes in the v3 version-defined frame, 358 occur in partial interviews, 8 are explicit do-not-know or refused responses, and 3 are blank outcomes in complete interviews. This strongly links missingness to interview completion. It does not reveal the unobserved outcomes or establish conditional independence of response.

The statement that all partial nonrespondents stopped before the state-added section is too strong: three 2021 partial interviews with missing quit outcomes already contain the earlier state-added menthol response SATQ1. An exact last-question analysis would need more detailed interview paradata.

| Area | Observed % | Response-cell adjusted % | Change pp | Adjusted SE pp |
| --- | --- | --- | --- | --- |
| Polk | 46.6 | 46.6 | -0.002 | 3.13 |
| Iowa | 46.3 | 46.2 | -0.042 | 1.04 |

Response cells use year, age, sex and education. The new SE includes first-order estimation of cell expansion factors. One recent statewide target cell has no respondents and represents approximately 0.0011% of target weight; adjusted estimates cover supported cells. This loss is zero for Polk.

| Assumption for missing Polk outcomes | Resulting prevalence % |
| --- | --- |
| All missing no | 41.4 |
| Missing odds half | 44.8 |
| Equal missing and observed rates | 46.6 |
| Missing odds double | 48.5 |
| All missing yes | 52.5 |

The corrected worst-case range is 41.4% to 52.5%. If missing respondents have half or twice the observed odds of a quit attempt, the resulting prevalence is 44.8% or 48.5%, respectively. These are explicit assumptions, not observed findings or confidence intervals. The near-zero calibration change cannot exclude these possibilities.

For 2023, all 34 smokers coded to QSTVER 20 have partial interviews. The codebook labels this category a single cell-phone questionnaire, but the supplied files do not establish whether its coding is fully independent of breakoff. V3 combined-version weighting is retained; a full-sample-weight alternative includes these records in nonresponse accounting. The main conclusion is stable, while response-rate interpretation remains conditional.

# Technical appendix source variables geography and population

| Years | Quit field | Analysis weight |
| --- | --- | --- |
| 2011-2020 | STOPSMK2 | _LLCPWT |
| 2021 | SATQ21 | _LLCPWT |
| 2022 | SACUQ2 | _LCPWTV1 |
| 2023 | SACUQ2 | _LCPWTVk times n_k / (n_1+n_2) |
| 2024 | SACUQ2 | _LCPWTV2 |
| 2025 | SATQ1 | _LLCPWT |

Valid quit responses are 1=yes and 2=no among current smokers. For 2023, n_k is the full sample on version k, not the number of smokers or responders. Version-specific frames retain all eligible records before estimating smokers as a domain.

| Text rule | Sensitivity % | PPV % | Reference FP | Reference FN |
| --- | --- | --- | --- | --- |
| Permissive | 95.43 | 99.80 | 26 | 614 |
| Conservative | 94.77 | 99.87 | 17 | 702 |

These classification statistics are conditional on the state county-raking category for 2013-2025, which can incorporate imputed county. The category is inferred from strong county-name anchors, not from public labels identifying each numeric category as Polk. Retaining the permissive rule is reasonable because it recovers 88 reference-Polk cases at the cost of 9 extra reference errors among the 97 removals under the conservative rule.

Nearby counties are Boone, Dallas, Jasper, Madison, Marion, Story and Warren. Selected other metros are Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott and Woodbury. These are analyst-defined sets. County-unknown records remain in statewide estimates and are excluded from the primary known-other-county comparison.

| Pooled 2011-2025 characteristic | Polk | Nearby | Selected metros | Iowa |
| --- | --- | --- | --- | --- |
| Respondents n | 14,569 | 11,437 | 34,287 | 124,819 |
| 65+ | 18.4 | 19.8 | 20.6 | 22.7 |
| Female | 51.5 | 48.3 | 51.0 | 50.7 |
| White, non-Hispanic | 80.5 | 89.9 | 85.1 | 87.2 |
| Black, non-Hispanic | 5.8 | 1.7 | 5.3 | 3.2 |
| <$25k | 14.5 | 13.8 | 17.2 | 16.3 |
| $75k+ | 38.2 | 38.7 | 32.5 | 30.9 |
| College graduate | 34.1 | 32.2 | 28.7 | 25.4 |

Population characteristic rows are weighted percentages except respondent counts. Detailed variable harmonization follows brfss_v4.py: _SMOKER3, six age groups, released binary sex, harmonized race/ethnicity, education, nominal income and poor mental-health days.

# Technical appendix estimation uncertainty and reproducibility

## Survey design and interval estimation

Ratios use the final annual or version-specific weight, strata _STSTR and PSUs _PSU, with years nested in strata and PSU identifiers. Domains retain the full eligible design. For p=sum(w D y)/sum(w D), the linearized score is w D (y-p)/sum(w D); records outside the domain contribute zero. Stratified variance uses centered PSU totals and a with-replacement m/(m-1) correction. Lone-PSU strata are grand-mean centered, with certainty handling retained as a sensitivity.

Pooled weights are divided by years pooled; proportions are population-weighted period ratios rather than equal-year averages. V3 normal critical values and logit prevalence intervals are retained. Nonoverlapping periods use independent-sample variances. Direct age standardization retains the six-group 2000 adult standard weights used in the earlier packages and age-specific covariance.

## Post period slope and response calibration

In the segmented model the post-period slope is beta_year + beta_slope_change. Its variance is V_year,year + V_change,change + 2 V_year,change. The v3 helper left this row's SE, interval and p value missing; v4 supplies the full linear contrast. The coefficient on post2021 is a descriptive level interruption, not an identified causal effect.

For response cell h, let W_h be target smoker weight, R_h respondent weight, f_h=W_h/R_h, and a identify a geographic domain. With adjusted p and denominator D=sum(w R a f), define r_h=sum_cell(w R a (y-p))/R_h. The calibration score is w [E r_h + R f_h {a(y-p)-r_h}]/D, where E denotes target smokers and R denotes respondents. This includes the estimated factor terms. A zero-response cell cannot be repaired by reweighting alone.

## Verification and scope

All 25 v3 tables reproduce within floating-point tolerance. Six mandatory independent-package mean/SE checks pass. Fifteen annual quit-attempt mean/SE calculations also match a separate score implementation. Three numerical derivative checks verify the new calibration score. All source bytes are hashed; every output is written under audit_v4, and the new notebook selects its unique brfss_v4 helper explicitly.

Self-report, unknown county residence, survey nonresponse, sparse subgroup cells, nominal income changes, and changing calibration and questionnaire versions remain limitations. The 2021 interruption cannot separate measurement from real behavior. Future causal or spatial work needs a specified exposure, credible comparison units, valid pre-treatment assumptions and inference suited to few treated counties. These data do not establish treatment effectiveness or cessation mechanisms.

Reproduce with audit_v4/Polk_BRFSS_v4.ipynb. Source hashes: input_manifest.json. Environment: requirements.txt. Validation: v3_reproduction.csv, tableA4_samplics_validation.csv, v4_calibration_derivative_checks.csv and outputs/v4_validation.json.

# Technical appendix raw sample percentages

## Current smoking raw percentages

| Year | Polk | Nearby | Selected metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 15.5 | 15.4 | 17.1 | 16.1 |
| 2012 | 16.0 | 11.9 | 15.8 | 15.1 |
| 2013 | 14.1 | 14.4 | 16.0 | 15.4 |
| 2014 | 16.5 | 12.6 | 15.1 | 15.0 |
| 2015 | 12.1 | 10.0 | 15.6 | 14.4 |
| 2016 | 15.4 | 9.7 | 14.0 | 13.6 |
| 2017 | 13.7 | 10.3 | 16.9 | 15.2 |
| 2018 | 14.8 | 11.6 | 15.3 | 15.1 |
| 2019 | 15.8 | 12.3 | 15.8 | 14.7 |
| 2020 | 14.4 | 12.3 | 13.2 | 14.1 |
| 2021 | 12.4 | 11.3 | 15.2 | 14.0 |
| 2022 | 12.2 | 10.3 | 15.0 | 14.1 |
| 2023 | 11.4 | 10.3 | 13.1 | 13.4 |
| 2024 | 11.4 | 9.6 | 12.5 | 12.3 |
| 2025 | 11.9 | 10.7 | 11.6 | 11.9 |

## Quit attempts raw percentages

| Year | Polk | Nearby | Selected metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 51.0 | 51.0 | 55.2 | 51.9 |
| 2012 | 59.0 | 46.9 | 57.8 | 55.4 |
| 2013 | 48.8 | 61.0 | 52.5 | 52.4 |
| 2014 | 46.3 | 50.0 | 50.3 | 50.5 |
| 2015 | 43.2 | 49.2 | 54.2 | 53.1 |
| 2016 | 47.0 | 54.9 | 52.2 | 49.5 |
| 2017 | 49.6 | 51.9 | 50.9 | 50.1 |
| 2018 | 50.6 | 46.6 | 49.5 | 50.4 |
| 2019 | 48.0 | 45.0 | 54.6 | 50.5 |
| 2020 | 52.3 | 52.9 | 51.0 | 50.5 |
| 2021 | 48.0 | 52.1 | 40.3 | 45.0 |
| 2022 | 41.9 | 37.5 | 45.2 | 44.6 |
| 2023 | 52.8 | 50.7 | 51.5 | 48.7 |
| 2024 | 55.6 | 38.5 | 44.3 | 47.2 |
| 2025 | 49.0 | 47.4 | 49.0 | 47.5 |

Raw sample percentages are not population estimates. Weighted counterparts, denominator n, effective n, response completion and survey uncertainty are supplied in the main tables.
