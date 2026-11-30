# Smoking and quit attempts in Polk County Iowa

Corrected findings from Iowa BRFSS 2011 to 2025 | November 30 2026

Adult cigarette smoking declined substantially in Polk County. Weighted prevalence fell from 19.5% in 2011-2013 to 11.9% in 2023-2025, a change of -7.6 percentage points (95% CI -10.1 to -5.1). The data also show persistent socioeconomic and racial differences within Polk.

The prior analysis reproduced computationally, but its conclusion that quit-attempt data ended in 2020 was incorrect. State-added questions allow a complete 2011-2025 series. Correct questionnaire-version weights are essential in 2022 and 2024. These are repeated annual cross sections; they do not follow individuals over time.

## Recent geographic comparisons

| Area | Current smoking % | Quit attempts % | Former smoker share % |
| --- | --- | --- | --- |
| Polk | 12.7 (11.6 to 13.9) | 46.0 (39.9 to 52.2) | 66.1 (63.3 to 68.8) |
| Nearby | 10.5 (9.4 to 11.8) | 49.0 (41.5 to 56.5) | 68.8 (65.6 to 71.8) |
| Other metros | 13.1 (12.3 to 13.8) | 46.0 (42.0 to 50.1) | 65.9 (64.1 to 67.6) |
| Iowa | 13.5 (13.1 to 13.9) | 46.3 (44.3 to 48.4) | 64.9 (64.0 to 65.8) |

Pooled 2021-2025. Cells show weighted percent and 95% CI. Smoking denominator: adults with known smoking status. Quit-attempt denominator: current smokers with valid responses in the eligible questionnaire sample. Former-smoker share denominator: ever smokers.

## What the findings support

Polk smoking was 2.2 points higher than the nearby comparison set in 2021-2025 (95% CI 0.5 to 3.9). There was no clear evidence that its decline differed from known other Iowa counties or selected other metros. This is not evidence of equivalence.

Polk quit attempts were estimated at 46.0% in 2021-2025 (95% CI 39.9 to 52.2). Lower recent point estimates warrant attention, but the Polk endpoint change remains imprecise. Black-White and income differences in smoking identify populations for further local assessment; these data do not identify why those differences arose.

Source: https://github.com/jsemprini/polk-brfss-test at input snapshot 9221552b25ce50c35b1688181a89643bb7953d43. All results use the conservative county crosswalk described in the appendix. Detailed tables and reproducible code accompany this report.

# Current cigarette smoking trends

![Figure](../outputs/figures/current_smoker_trends.png)

| Year | Polk | Nearby | Other metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 21.6 (18.1 to 25.5) | 19.3 (15.7 to 23.6) | 21.0 (18.8 to 23.3) | 20.4 (19.1 to 21.6) |
| 2012 | 18.5 (15.4 to 22.1) | 15.8 (12.4 to 20.0) | 18.7 (16.5 to 21.1) | 18.1 (17.0 to 19.3) |
| 2013 | 18.6 (15.2 to 22.5) | 18.2 (14.3 to 22.9) | 19.4 (17.1 to 21.9) | 19.5 (18.3 to 20.8) |
| 2014 | 19.5 (16.1 to 23.5) | 17.1 (13.5 to 21.4) | 16.9 (14.7 to 19.2) | 18.5 (17.3 to 19.7) |
| 2015 | 17.7 (13.8 to 22.4) | 13.1 (9.4 to 17.9) | 18.3 (15.7 to 21.3) | 18.1 (16.7 to 19.5) |
| 2016 | 17.6 (14.3 to 21.5) | 10.2 (7.6 to 13.5) | 17.5 (15.2 to 20.1) | 16.7 (15.6 to 18.0) |
| 2017 | 14.9 (12.3 to 17.9) | 12.0 (9.4 to 15.2) | 19.1 (17.1 to 21.4) | 17.1 (16.0 to 18.2) |
| 2018 | 16.5 (14.1 to 19.1) | 11.7 (9.5 to 14.4) | 16.5 (14.8 to 18.5) | 16.6 (15.7 to 17.5) |
| 2019 | 17.2 (14.8 to 20.0) | 13.7 (11.3 to 16.5) | 16.8 (15.1 to 18.7) | 16.4 (15.5 to 17.3) |
| 2020 | 17.2 (14.3 to 20.5) | 12.8 (10.2 to 16.0) | 14.1 (12.6 to 15.7) | 15.8 (14.9 to 16.7) |
| 2021 | 13.5 (11.0 to 16.5) | 11.1 (8.6 to 14.2) | 15.4 (13.6 to 17.3) | 14.6 (13.7 to 15.6) |
| 2022 | 14.4 (11.6 to 17.8) | 10.8 (8.2 to 14.3) | 14.2 (12.6 to 15.9) | 14.7 (13.8 to 15.8) |
| 2023 | 13.0 (10.5 to 16.0) | 10.3 (7.9 to 13.4) | 11.8 (10.2 to 13.6) | 13.7 (12.8 to 14.7) |
| 2024 | 10.7 (8.6 to 13.2) | 9.3 (7.1 to 12.2) | 13.1 (11.4 to 15.1) | 12.9 (12.0 to 13.8) |
| 2025 | 12.0 (9.8 to 14.7) | 10.9 (8.6 to 13.7) | 10.9 (9.5 to 12.5) | 11.7 (10.9 to 12.5) |

Weighted percentages with 95% logit intervals. Other metros means the seven selected comparison counties. Raw sample percentages appear later; denominators, effective sample sizes and event counts are in annual_estimates.csv.

The survey-weighted linear trend in Polk was -0.62 percentage points per year (95% CI -0.81 to -0.43). Its slope differed from known other Iowa counties by -0.12 points per year (95% CI -0.32 to 0.08; p=0.254). A single linear slope summarizes the series and does not require every year to decline.

In 2021-2025, Polk prevalence was 12.7% crude and 12.8% age-standardized; Iowa was 13.5% and 14.3%, respectively. Age standardization describes composition differences and does not remove all confounding.

# Past year cigarette quit attempts

![Figure](../outputs/figures/quit_attempt_trends.png)

| Year | Polk | Nearby | Other metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 55.1 (45.2 to 64.6) | 56.2 (44.6 to 67.2) | 58.9 (52.8 to 64.7) | 54.8 (51.3 to 58.3) |
| 2012 | 58.6 (48.3 to 68.2) | 57.1 (44.3 to 69.0) | 59.1 (52.2 to 65.6) | 57.7 (54.1 to 61.2) |
| 2013 | 54.8 (43.8 to 65.4) | 57.8 (43.5 to 70.8) | 53.3 (46.3 to 60.2) | 52.7 (49.0 to 56.3) |
| 2014 | 50.3 (39.8 to 60.8) | 58.4 (45.6 to 70.1) | 54.5 (47.2 to 61.7) | 55.2 (51.6 to 58.8) |
| 2015 | 51.0 (37.5 to 64.2) | 54.7 (37.6 to 70.8)* | 61.3 (52.8 to 69.1) | 56.4 (52.1 to 60.7) |
| 2016 | 50.3 (39.0 to 61.6) | 53.3 (38.1 to 67.9)* | 56.6 (48.8 to 64.1) | 52.5 (48.5 to 56.5) |
| 2017 | 49.5 (39.5 to 59.6) | 61.2 (48.7 to 72.5) | 54.5 (48.1 to 60.7) | 52.7 (49.3 to 56.2) |
| 2018 | 52.2 (43.7 to 60.6) | 48.0 (37.2 to 59.0) | 50.6 (44.3 to 56.8) | 51.8 (48.8 to 54.9) |
| 2019 | 50.0 (41.7 to 58.3) | 46.5 (36.6 to 56.8) | 55.3 (49.4 to 61.1) | 51.6 (48.6 to 54.6) |
| 2020 | 56.2 (46.1 to 65.9) | 50.9 (39.1 to 62.6) | 49.4 (43.5 to 55.3) | 52.3 (49.2 to 55.5) |
| 2021 | 52.7 (41.2 to 63.9) | 57.9 (44.0 to 70.6)* | 41.6 (34.8 to 48.7) | 45.8 (42.1 to 49.5) |
| 2022 | 35.7 (21.9 to 52.2)* | 37.5 (19.0 to 60.5)* | 48.4 (39.1 to 57.8) | 43.8 (38.6 to 49.2) |
| 2023 | 46.8 (35.3 to 58.6) | 56.6 (42.4 to 69.8)* | 48.0 (40.1 to 56.1) | 47.2 (43.3 to 51.0) |
| 2024 | 50.6 (33.8 to 67.3)* | 45.5 (25.0 to 67.6)* | 41.1 (30.7 to 52.5) | 47.3 (41.7 to 52.9) |
| 2025 | 45.6 (35.0 to 56.7) | 45.3 (32.8 to 58.4) | 53.2 (45.5 to 60.8) | 47.9 (44.0 to 51.8) |

Percent of current cigarette smokers. Asterisk: n or Kish effective n below 50, or RSE above 30%, or a boundary estimate. These are analyst screening rules, not an official publication standard. Split forms reduce the annual sample in 2022 and 2024.

Polk quit attempts were 56.0% in 2011-2013 and 47.5% in 2023-2025, a change of -8.6 points (95% CI -18.3 to 1.1; p=0.083). The full-series Polk slope was -0.69 points per year (95% CI -1.40 to 0.02). Iowa overall showed a declining descriptive trend of -0.76 points per year.

Quit attempts among people who still smoke omit successful recent quitters. These estimates cannot establish motivation, treatment uptake, relapse, or the success rate of attempts. Missing quit responses increased after 2020, which limits interpretation of the extended trend.

# Smoking disparities within Polk County

![Figure](../outputs/figures/polk_disparities.png)

| Group | 2011-2015 % | 2021-2025 % | Recent n |
| --- | --- | --- | --- |
| Black, non-Hispanic | 22.1 (14.9 to 31.3) | 21.9 (15.9 to 29.2) | 314 |
| White, non-Hispanic | 18.6 (16.9 to 20.5) | 12.4 (11.2 to 13.8) | 3656 |
| <$25k | 34.4 (29.8 to 39.4) | 27.5 (22.8 to 32.6) | 542 |
| $75k+ | 10.1 (8.1 to 12.4) | 7.4 (6.1 to 9.0) | 1991 |
| Less than high school | 37.7 (29.4 to 46.8) | 24.4 (18.4 to 31.7) | 284 |
| College graduate | 6.4 (5.1 to 8.0) | 4.9 (3.9 to 6.1) | 2040 |
| Poor mental health 14+ days | 36.2 (29.8 to 43.2) | 22.9 (19.4 to 26.8) | 733 |
| Poor mental health 0-13 days | 17.1 (15.4 to 18.8) | 10.8 (9.7 to 12.1) | 4090 |

Recent smoking prevalence was 27.5% below $25,000 household income and 7.4% at $75,000 or more, a ratio of 3.70. Income categories are nominal dollars and do not measure the same real purchasing power throughout the study.

Black non-Hispanic adults had prevalence of 21.9%, compared with 12.4% among White non-Hispanic adults. The recent gap was 9.4 points (95% CI 2.6 to 16.2). The Black-specific change estimate is very imprecise; a point estimate near its early level does not establish that no decline occurred.

NH means non-Hispanic. Groups overlap across demographic dimensions. Age-standardized subgroup results are provided in polk_subgroups.csv, with uncertainty. Disparity estimates are descriptive and are not adjusted causal effects.

# Changes in disparities and former smoker share

## Smoking gaps and their changes

| Comparison | Recent gap pp | Change in gap pp and 95% CI | p | BH q |
| --- | --- | --- | --- | --- |
| Black vs White NH | 9.4 | 6.0 (-4.8 to 16.8) | 0.275 | 0.385 |
| Hispanic vs White NH | -1.6 | -3.6 (-13.4 to 6.2) | 0.470 | 0.470 |
| <$25k vs $75k+ | 20.1 | -4.3 (-11.7 to 3.0) | 0.251 | 0.385 |
| <HS vs college | 19.5 | -11.7 (-22.9 to -0.6) | 0.039 | 0.138 |
| 14+ vs 0-13 poor mental health days | 12.1 | -7.1 (-15.1 to 0.8) | 0.080 | 0.186 |
| Men vs women | 3.9 | -1.5 (-5.7 to 2.6) | 0.465 | 0.470 |
| 45-54 vs 18-24 | 11.4 | 14.6 (6.3 to 22.9) | 0.001 | 0.004 |

Change compares the 2021-2025 gap with the 2011-2015 gap. Confidence intervals and p values are unadjusted. BH q addresses seven exploratory smoking gap-change tests. Full results include all outcomes and a 21-test family sensitivity.

The education gap narrowed by 11.7 points in the point estimates (unadjusted p=0.039), but its BH q was 0.138. This is exploratory evidence of narrowing. The age contrast remained detectable after multiplicity adjustment. The Black-White gap change had p=0.275; this does not demonstrate that the gap is stable or will widen in the future.

## Former smokers among ever smokers

| Area | 2011-2015 % | 2016-2020 % | 2021-2025 % |
| --- | --- | --- | --- |
| Polk | 55.9 (52.9 to 58.9) | 59.3 (56.6 to 61.9) | 66.1 (63.3 to 68.8) |
| Nearby | 57.7 (54.1 to 61.2) | 66.4 (63.4 to 69.2) | 68.8 (65.6 to 71.8) |
| Other metros | 57.8 (55.9 to 59.8) | 58.8 (57.0 to 60.6) | 65.9 (64.1 to 67.6) |
| Iowa | 57.1 (56.1 to 58.1) | 59.8 (58.9 to 60.7) | 64.9 (64.0 to 65.8) |

Using three-year endpoints, the former-smoker share in Polk rose from 55.9% to 68.1% (change 12.2 points; 95% CI 7.2 to 17.1). This is a stock measured among surviving resident ever smokers, not a flow of successful quit attempts. Age, initiation, mortality, migration, cohort replacement and cessation can all change it.

Lower former-smoker shares among some demographic groups warrant investigation. They do not establish lower cessation success, equivalent opportunities to quit, or a specific failure of treatment. The subgroup quit-attempt estimates cannot resolve those mechanisms.

# Technical appendix harmonization and geography

The analysis includes 124,819 Iowa respondents across 15 survey years. All records have _STATE=19, positive final weights, nonmissing strata and PSUs, and unique annual respondent identifiers. Current smoking agrees with the independent _RFSMOK3 risk indicator in all 120,401 jointly valid records.

## Quit attempt crosswalk

| Years | Data field | Applicable weight | Questionnaire evidence |
| --- | --- | --- | --- |
| 2011-2020 | STOPSMK2 | _LLCPWT | 2011-2020 core |
| 2021 | SATQ21 | _LLCPWT | 2021 p 16 |
| 2022 | SACUQ2 | _LCPWTV1 | 2022 p 21 Form A |
| 2023 | SACUQ2 | _LLCPWT | 2023 p 12 both forms |
| 2024 | SACUQ2 | _LCPWTV2 | 2024 p 23 Form B |
| 2025 | SATQ1 | _LLCPWT | 2025 p 19 |

Page numbers refer to PDF pages in questions/. The 2022 and 2024 version-specific codebooks corroborate the form-weight design. In those years, every observed quit response belongs to the stated weighted version. Missing values in STOPSMK2 do not mean the question was absent from the survey.

## Other harmonized variables

Current smoking: _SMOKER3 codes 1 or 2 versus 3 or 4; code 9 is missing. Former-smoker share: code 3 versus 1 or 2 among ever smokers. Age: _AGE_G six adult groups. Education: _EDUCAG four categories. Race and ethnicity: _RACEGR2, _RACEGR3 or _RACEGR4 by availability, with Hispanic origin represented separately and other or multiracial non-Hispanic groups combined. Sex: _SEX, SEX1 or SEX by availability; this is the released binary survey variable, not a comprehensive measure of gender. Income: INCOME2 through 2020 and INCOME3 thereafter; high-income categories are collapsed to $75,000 or more. Frequent mental distress: MENTHLTH 14-30 days versus 1-13 days or code 88 for none.

## County reconstruction and comparison sets

The conservative crosswalk assigns 92.3% of respondents and identifies 14,468 Polk respondents. Exact names and explicit aliases require a unique region-consistent candidate. Other text requires a county-name similarity of at least 0.85 and a 0.10 lead over the next county name. These analyst-selected cutoffs reduce arbitrary assignments; they do not establish higher measured accuracy without restricted county codes.

Nearby counties are Boone, Dallas, Jasper, Madison, Marion, Story and Warren. Selected other metros are Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott and Woodbury. Alternative six-county and four-metro lists from the request are sensitivity analyses. County-unknown respondents remain in Iowa overall; primary disjoint geographic tests use only known other counties.

The state region field changes from six categories to seven in 2025. The crosswalk is learned within year. Region agreement is a coarse consistency check, not independent county-level validation.

# Technical appendix survey estimation and verification

## Weighted ratios and domain variance

For a domain D with observed binary outcome y, p = sum(w D y) / sum(w D). A respondent outside the domain or with missing outcome contributes zero to the linearized score z = w D (y - p) / sum(w D). These zero-score records stay in the full eligible design. Scores are summed within PSU and centered within stratum. The with-replacement variance is the sum across strata of m/(m-1) times squared centered PSU totals. This is a design-based ratio estimator, not an unweighted mean or an effective-sample-size binomial variance.

For quit attempts in 2022 and 2024, the design first selects the full sample with positive _LCPWTV1 or _LCPWTV2, respectively. It then estimates current smokers as a domain. Respondents in unasked forms are not treated as ordinary missing responses and are not weighted with _LLCPWT. Other outcomes use the full annual final weight. No finite population correction is used.

## Pooling intervals and age standardization

Strata and PSUs are nested in survey year. Pooled weights are divided by the number of years; ratios are therefore population-weighted period averages, not equal-year arithmetic means. Proportion intervals use a logit transformation and a t critical value based on full-design PSUs minus strata. Nonoverlapping period changes use independent-sample variances and normal intervals. Direct age standardization uses the retained six-group 2000 US adult standard weights: 0.128810, 0.182648, 0.219077, 0.181650, 0.117541 and 0.170274. Age-specific covariance is retained.

## Singletons trends and exploratory testing

Five full-sample strata contain a lone PSU across 2021, 2022 and 2024. The main estimator centers lone-PSU scores at the grand mean rather than assuming certainty. The certainty convention is a sensitivity; the largest annual SE difference across the reported comparisons is 0.0005 percentage points. This issue does not explain the major findings.

Trends use weighted linear probability regression on survey year with a stratified sandwich covariance. Geographic divergence uses a year-by-group interaction on disjoint domains. The known-other-county comparator excludes unknown county records. An additional comparator including all respondents not assigned to Polk is supplied. These are descriptive regressions. Benjamini-Hochberg adjustment addresses exploratory disparity gap tests; nominal confidence intervals are not simultaneous intervals.

## Verification

All 17 original CSV tables reproduced within numerical tolerance. Five corrected point-estimate and standard-error comparisons match samplics, including both split-form years. For that package comparison alone, singleton strata are removed in both implementations. Main outputs retain them with centering. Additional checks verify source hashes, geography and coding constraints, invariance to multiplying all weights by a constant, and equality of person-level and annual-aggregate weighted regression slopes.

The recorded environment and all check results are in requirements.txt, run_metadata.json, independent_validation.csv and original_replication_comparison.csv.

# Technical appendix sensitivities and missing data

| Polk county assignment rule | Smoking % and 95% CI | Quit attempts % and 95% CI |
| --- | --- | --- |
| Conservative primary | 12.7 (11.6 to 13.9) | 46.0 (39.9 to 52.2) |
| Original crosswalk | 12.7 (11.6 to 14.0) | 46.8 (40.7 to 53.0) |
| Exact names only | 12.7 (11.5 to 13.9) | 46.2 (40.1 to 52.4) |
| Original request lists | 12.7 (11.6 to 13.9) | 46.0 (39.9 to 52.2) |
| County raking proxy | 12.9 (11.8 to 14.1) | 46.1 (40.1 to 52.1) |

Pooled 2021-2025. The county-raking proxy is an empirically inferred Polk category in _LLCPM13, available from 2013. It is a corroborating sensitivity, not a documented restricted county identifier. Alternative county lists change comparators rather than Polk membership.

Polk smoking estimates are similar across the examined county rules. The conservative analysis also preserves the original report's broad pattern of recent disparities. The table above compares overall county estimates and does not validate each subgroup assignment. County matching affects coverage as well as precision, and the results do not prove that missing county assignments are random.

## Quit attempt nonresponse bounds

| Period | Area | Weighted missing % | Worst case prevalence range % |
| --- | --- | --- | --- |
| 2011-2015 | Polk | 0.1 | 53.8 to 53.9 |
| 2011-2015 | Iowa | 0.1 | 55.2 to 55.4 |
| 2021-2025 | Polk | 10.9 | 41.0 to 51.9 |
| 2021-2025 | Iowa | 9.9 | 41.7 to 51.7 |

Bounds assign every missing quit response among eligible current smokers to no or to yes. They are not confidence intervals and do not account for sampling uncertainty. The period is population weighted using the applicable annual or version weight.

Among unweighted eligible current smokers, valid quit responses cover roughly 99-100% before 2021 and 90-93% thereafter. Later questionnaire placement, breakoff and other missingness may contribute, but the repository does not establish a mechanism. Complete-case estimates assume the remaining respondents adequately represent the target domain after weighting. The bounds make the dependence on unobserved responses explicit.

Smoking status is missing for 0.4-5.2% of respondents by year; income nonresponse is retained as a separate category. The conservative county rule leaves 7.7% unassigned overall, with a higher share in some later years. Missingness rates and weighted county-unknown shares are tabulated separately. No outcome or county imputation is used.

The supplied weights are raking-derived throughout this series, but geographic categories and calibration margins change. County-related margins appear in the codebooks and do not justify describing the weights as exclusively state-calibrated. The repository does not provide an external benchmark validating every reconstructed county total. These remain direct survey domain estimates, not official small-area model estimates.

# Study population and raw sample estimates

The following percentages describe the pooled 2011-2025 study population using the released weights and conservative county assignments. Denominators exclude unknown values for the characteristic, except income, whose nonresponse category is retained.

| Characteristic | Polk | Nearby | Other metros | Iowa |
| --- | --- | --- | --- | --- |
| Respondents unweighted n | 14,468 | 11,267 | 33,392 | 124,819 |
| Age 18-24 | 11.7 | 18.3 | 15.2 | 13.6 |
| Age 65+ | 18.4 | 19.8 | 20.7 | 22.7 |
| Female | 51.6 | 48.2 | 51.1 | 50.7 |
| White non-Hispanic | 80.6 | 90.0 | 85.2 | 87.2 |
| Black non-Hispanic | 5.8 | 1.7 | 5.4 | 3.2 |
| Hispanic | 6.8 | 3.0 | 4.4 | 5.2 |
| Income <$25k | 14.4 | 13.8 | 17.1 | 16.3 |
| Income $75k+ | 38.2 | 38.6 | 32.7 | 30.9 |
| Income not reported | 12.4 | 13.6 | 14.0 | 15.1 |
| Less than high school | 7.6 | 5.0 | 7.4 | 8.7 |
| College graduate | 34.2 | 32.2 | 28.9 | 25.4 |

## Annual unweighted smoking percentages

| Year | Polk | Nearby | Other metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 15.4 | 15.4 | 16.6 | 16.1 |
| 2012 | 16.0 | 12.0 | 15.5 | 15.1 |
| 2013 | 14.1 | 14.2 | 15.9 | 15.4 |
| 2014 | 16.6 | 12.6 | 14.8 | 15.0 |
| 2015 | 12.2 | 10.3 | 15.3 | 14.4 |
| 2016 | 15.3 | 9.7 | 13.9 | 13.6 |
| 2017 | 13.6 | 10.4 | 16.8 | 15.2 |
| 2018 | 14.8 | 11.4 | 15.2 | 15.1 |
| 2019 | 15.9 | 12.3 | 15.5 | 14.7 |
| 2020 | 14.4 | 12.3 | 13.1 | 14.1 |
| 2021 | 12.5 | 11.3 | 15.2 | 14.0 |
| 2022 | 12.2 | 10.2 | 15.0 | 14.1 |
| 2023 | 11.3 | 10.1 | 13.2 | 13.4 |
| 2024 | 11.4 | 9.3 | 12.4 | 12.3 |
| 2025 | 11.8 | 10.8 | 11.7 | 11.9 |

These are raw respondent percentages, not population prevalence. The weighted counterparts and 95% CIs are on the smoking trends page. Exact denominator n, events, weighted denominator and effective n are in annual_estimates.csv. Geography counts for each year are in geography_sample_sizes.csv.

# Raw quit attempt estimates and local priorities

| Year | Polk | Nearby | Other metros | Iowa |
| --- | --- | --- | --- | --- |
| 2011 | 50.7 | 51.0 | 55.1 | 51.9 |
| 2012 | 59.0 | 46.9 | 57.4 | 55.4 |
| 2013 | 49.2 | 61.7 | 52.7 | 52.4 |
| 2014 | 46.3 | 50.5 | 51.1 | 50.5 |
| 2015 | 43.2 | 49.2 | 54.7 | 53.1 |
| 2016 | 47.7 | 55.1 | 52.7 | 49.5 |
| 2017 | 49.6 | 51.9 | 50.5 | 50.1 |
| 2018 | 50.6 | 45.0 | 49.2 | 50.4 |
| 2019 | 48.0 | 45.5 | 53.8 | 50.5 |
| 2020 | 51.9 | 52.9 | 50.4 | 50.5 |
| 2021 | 48.0 | 52.9 | 40.5 | 45.0 |
| 2022 | 40.5 | 37.5 | 45.1 | 44.6 |
| 2023 | 52.5 | 51.6 | 50.8 | 48.7 |
| 2024 | 53.8 | 37.5 | 44.0 | 47.2 |
| 2025 | 48.5 | 47.4 | 49.8 | 47.5 |

Raw percentages of current smokers with valid responses; 2022 and 2024 use only the eligible questionnaire version. Population estimates require the corresponding weights.

## Opportunities supported by these descriptive data

Prioritize local assessment of tobacco support access among adults with lower incomes, less education, and frequent mental distress. These populations have higher smoking prevalence and make up substantial portions of Polk smokers. Outreach partnerships with safety-net clinics, community organizations and behavioral-health services are plausible channels to evaluate; these data do not estimate their effects.

Work with Black community partners to assess barriers, preferences and treatment access. The recent Black-White smoking gap remains after coarse age standardization, but its cause is not identified. Statewide menthol estimates provide context only: the Black estimate is based on 60 respondents and a Kish effective n of about 23, so it cannot characterize Polk specifically.

Continue measuring cigarette quit attempts through the existing state-added questions. Preserve consistent wording, record questionnaire version, use the appropriate version weight and monitor response completion. Increasing usable annual samples would improve local precision. Do not recommend restoring a question that these files show was already being asked.

## Limits and future policy evaluation

Self-report, survey nonresponse, uncertain county assignments, sparse subgroup samples, nominal income shifts and changing survey calibration limit inference. Cigarette smoking does not capture e-cigarettes or all nicotine use. Neither a lower former-smoker share nor a nonsignificant quit-attempt contrast identifies a cessation mechanism.

A future difference-in-differences analysis needs a defined intervention date or continuous exposure, credible untreated counterfactuals, pre-treatment periods, no anticipatory effects and an exposure-specific identification argument. Similar full-series slopes are not a parallel-trends test. Continuous treatment requires methods suited to its dose and timing; binary adoption estimators are not automatically sufficient. With one treated county, conventional many-cluster inference is unsuitable without further justification. Spatial analysis should propagate direct-estimate uncertainty and avoid treating noisy county rates as error-free outcomes.
