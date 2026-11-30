# Smoking and Quit Attempts in Polk County, Iowa: BRFSS 2011–2025

Nov 30, 2026 · @Jason Semprini

## Executive highlights

Adult smoking in Polk County fell by about 40% from 2011 to 2025, in step with Iowa and its metro peers. But the decline skipped Black adults, and smoking stays concentrated among lower-income, less-educated and middle-aged residents.

- **Steady decline.** Current smoking fell from 19.5% (2011–2013) to 11.9% (2023–2025), down 7.6 points, or about 0.6 points a year. Roughly 45,000 Polk adults still smoke.
- **Polk tracks the state.** In every 5-year period, Polk was within 1 point of the rest of Iowa, and its trend did not diverge (difference −0.10 points/year, p = 0.34). Age-adjusted, Polk sat slightly below the state in 2021–2025 (12.8% vs 14.3%). The seven nearby counties stayed 2–5 points lower than Polk throughout.
- **Quitting.** About half of Polk smokers tried to quit each year, with no change from 2011–2013 (56%) to 2018–2020 (53%). The question was not asked in Iowa after 2020. The quit ratio (former ÷ ever smokers) rose from 56% to 68%, so more people who ever smoked have now stopped.
- **A widening racial gap.** Smoking among Black adults held at about 22% while it fell to 12.5% among White adults. The gap grew from 3 to 9 points. The 2021–2025 gap is statistically significant, but the widening itself is not yet (p = 0.28). Black former smokers make up only 43% of Black ever-smokers, versus 68% for White.
- **Steep socioeconomic gradient.** In 2021–2025, 28% of adults with household income under $25,000 smoked, versus 7% at $75,000 or more. The gap between adults without a high-school diploma and college graduates narrowed significantly, from 31 to 20 points.
- **Smoking has moved to middle age.** Smoking among 18–24-year-olds collapsed from 24% to 5%. Adults aged 35–64 now account for 63% of Polk's smokers.
- **Mental health.** Adults with frequent mental distress smoke at twice the rate of other adults (23% vs 11%) and make up 29% of all smokers.

The public files have no numeric county code, so county was rebuilt from a typed county-name field and checked against the state's region variable (99.7% agreement). Details are in the technical appendix.

## Data and approach

The analysis uses all 15 Iowa BRFSS public-use files (2011–2025; 124,819 adult respondents, 14,569 in Polk County). It applies the full complex survey design to every estimate. All code, tables and figures are in the [polk-brfss-test repository](https://github.com/jsemprini/polk-brfss-test) under `analysis/`.

| Geography | Counties | Respondents, 2011–2025 |
| --- | --- | --- |
| Polk County | Polk | 14,569 |
| Nearby counties | All six counties bordering Polk (Boone, Dallas, Jasper, Marion, Story, Warren) plus Madison, part of the Des Moines metro | 11,437 |
| Other metro counties | Core counties of Iowa's other metro areas: Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott, Woodbury | 34,287 |
| Iowa overall | Every respondent, including the 4.5% whose county could not be identified | 124,819 |

**Outcomes**

- **Current smoking**: smoked at least 100 cigarettes in their lifetime and now smokes every day or some days (`_SMOKER3`). Available 2011–2025.
- **Quit attempt**: among current smokers, stopped smoking for a day or longer in the past 12 months while trying to quit (`STOPSMK2`). Available 2011–2020 only; from 2021 it moved to an optional module Iowa did not field.
- **Quit ratio**: former smokers as a share of ever smokers. Available 2011–2025 and used to track cessation after 2020.

**Methods in brief.** Estimates use the final weight `_LLCPWT`, strata `_STSTR` and PSU `_PSU`, with Taylor-series (linearization) standard errors and domain estimation. Trends come from survey-weighted regression on year. Divergence is tested with a geography × year interaction. Polk subgroup estimates pool five-year periods for precision. Estimates based on fewer than 50 respondents, or with a relative standard error above 30%, are flagged as less reliable.

## Study population

Compared with the state, Polk's adults are younger, more highly educated, higher-income and more racially and ethnically diverse. That is why the report shows both crude and age-adjusted smoking rates.

| Characteristic (weighted %, pooled 2011–2025) | Polk County | Nearby counties | Other metro counties | Iowa overall |
| --- | --- | --- | --- | --- |
| Respondents (unweighted n) | 14,569 | 11,437 | 34,287 | 124,819 |
| Adults represented per year (weighted) | 341,514 | 244,078 | 673,906 | 2,432,811 |
| Age 18–34 | 30.7 | 33.9 | 32.3 | 29.4 |
| Age 65+ | 18.4 | 19.8 | 20.6 | 22.7 |
| College graduate | 34.1 | 32.2 | 28.7 | 25.4 |
| Less than high school | 7.6 | 5.0 | 7.5 | 8.7 |
| Household income under $25k | 14.5 | 13.8 | 17.2 | 16.3 |
| Household income $75k+ | 38.2 | 38.7 | 32.5 | 30.9 |
| Income not reported | 12.4 | 13.6 | 14.0 | 15.1 |
| White, non-Hispanic | 80.5 | 89.9 | 85.1 | 87.2 |
| Black, non-Hispanic | 5.8 | 1.7 | 5.3 | 3.2 |
| Hispanic | 6.9 | 3.0 | 4.5 | 5.2 |
| Other or multiracial, non-Hispanic | 6.8 | 5.4 | 5.1 | 4.4 |
| Female | 51.5 | 48.3 | 51.0 | 50.7 |

Unweighted (raw sample) smoking rates average about 2 points below weighted rates, and up to 6 points in early years, because older adults are over-represented among respondents. The annual unweighted and weighted rates are in Table 2 of the repository (`table2_smoking_annual.csv`). Weighted county totals are slightly low because respondents with an unidentified county are excluded from the county groups.

## Current smoking trends

Polk's adult smoking rate fell from 21.7% in 2011 to 12.1% in 2025. That pace was no different from the rest of Iowa or the other metro counties.

&#91;embedded content: Iowa BRFSS 2011–2025, weighted (\_LLCPWT); 95% CIs by Taylor linearization. Repository table2\_smoking\_annual.csv; all four areas with CIs in fig1\_smoking\_trends.png\]

Year-to-year swings in Polk are mostly sampling noise; single-year intervals span about ±3 points. Pooled 5-year estimates and trend tests are steadier:

| Area | 2011–2015 | 2016–2020 | 2021–2025 | Change per year, 2011–2025 (points, 95% CI) | Polk's trend minus this area's (points/year) |
| --- | --- | --- | --- | --- | --- |
| Polk County | 19.1 (19.1) | 16.7 (16.6) | 12.7 (12.8) | −0.62 (−0.80 to −0.43) | — |
| Nearby counties | 16.7 (17.1) | 12.1 (12.9) | 10.6 (11.3) | −0.55 (−0.75 to −0.35) | −0.07 (p = 0.64) |
| Other metro counties | 19.3 (19.7) | 16.9 (17.9) | 13.1 (13.7) | −0.65 (−0.77 to −0.53) | +0.03 (p = 0.79) |
| Iowa overall | 18.9 (19.8) | 16.5 (17.4) | 13.5 (14.3) | −0.53 (−0.60 to −0.47) | −0.10 vs rest of Iowa (p = 0.34) |

Cells show crude % with age-adjusted % in parentheses (2000 US standard). Polk differed from the rest of Iowa by less than 1 point in every period: +0.2 (95% CI −1.6 to 2.0), +0.2 (−1.2 to 1.6) and −0.9 (−2.2 to 0.3). The nearby counties' lower rate reflects a sharp drop around 2015–2016 that has held since.

## Quit attempts and quit ratio

About half of Polk's smokers tried to quit in any given year. That share did not change from 2011 to 2020 and matched the state. Meanwhile, the share of ever-smokers who have quit rose by 12 points.

&#91;embedded content: Iowa BRFSS, weighted; quit attempts 2011–2020 (STOPSMK2), quit ratio 2011–2025 (\_SMOKER3). Repository tables 3–4; all four areas in fig2 and fig3\]

| Area | Quit attempt 2011–2013 (%) | Quit attempt 2018–2020 (%) | Change (points, 95% CI) | Quit ratio 2011–2013 (%) | Quit ratio 2023–2025 (%) | Change (points, 95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| Polk County | 56.2 | 52.9 | −3.2 (−11.1 to 4.7) | 55.9 | 67.9 | +12.0 (7.1 to 17.0) |
| Nearby counties | 56.9 | 48.9 | −8.0 (−17.7 to 1.7) | 57.3 | 69.2 | +11.9 (6.1 to 17.7) |
| Other metro counties | 57.0 | 52.4 | −4.7 (−9.7 to 0.4) | 55.4 | 68.0 | +12.6 (9.4 to 15.9) |
| Iowa overall | 55.0 | 51.9 | −3.1 (−5.8 to −0.3) | 56.2 | 66.5 | +10.3 (8.6 to 12.0) |

- **No Polk-specific quitting gap.** Polk smokers' quit-attempt rate was within 2 points of the rest of Iowa in both 2011–2015 (−1.6, 95% CI −6.9 to 3.7) and 2016–2020 (−0.6, −5.2 to 4.1). Its quit-ratio trend did not differ from the rest of the state (+0.18 points/year, p = 0.36).
- **Statewide, attempts edged down** by about 3 points. Polk's change was similar but too imprecise to tell from zero, with 88–179 smokers sampled a year.
- **Reading the quit ratio.** It rises when more smokers quit, but also when fewer young people start, because the remaining ever-smokers are older. Both are happening here (see disparities by age). It complements annual quit attempts but does not replace them.

## Disparities within Polk County

Smoking fell in nearly every Polk group from 2011–2015 to 2021–2025, except among Black adults. Their rate stayed near 22%, while the White rate fell to 12.5%. Income and education gaps remain the widest in absolute terms.

&#91;embedded content: Iowa BRFSS, Polk County respondents, pooled 2011–2015 and 2021–2025, weighted. Repository tables 6 and 8; hover a dot for its 95% CI and n\]

| Comparison (Polk, current smoking unless noted) | Gap 2011–2015 (points, 95% CI) | Gap 2021–2025 (points, 95% CI) | Rate ratio, then → now | Change in gap (points, 95% CI) | Reading |
| --- | --- | --- | --- | --- | --- |
| Black NH vs White NH | +3.3 (−5.1 to 11.6) | +9.2 (2.5 to 16.0) | 1.18 → 1.74 | +6.0 (−4.8 to 16.7) | Gap emerged; widening not yet significant |
| Hispanic vs White NH | +2.0 (−7.1 to 11.2) | −1.5 (−5.1 to 2.1) | 1.11 → 0.88 | −3.6 (−13.4 to 6.3) | No gap |
| Income under $25k vs $75k+ | +24.1 (18.9 to 29.4) | +20.4 (15.3 to 25.5) | 3.39 → 3.75 | −3.7 (−11.1 to 3.6) | Absolute gap stable; relative gap grew |
| Less than high school vs college graduate | +31.2 (22.3 to 40.1) | +19.8 (13.1 to 26.5) | 5.78 → 5.04 | −11.4 (−22.5 to −0.2) | Narrowed significantly |
| Frequent mental distress vs not | +19.1 (12.2 to 26.1) | +12.0 (8.1 to 15.9) | 2.12 → 2.11 | −7.1 (−15.0 to 0.8) | Narrowed in points; ratio unchanged |
| Men vs women | +5.4 (2.0 to 8.8) | +3.7 (1.3 to 6.1) | 1.33 → 1.34 | −1.7 (−5.8 to 2.4) | Stable |
| Ages 45–54 vs 18–24 | −3.1 (−10.3 to 4.2) | +11.4 (7.4 to 15.3) | 0.87 → 3.17 | +14.4 (6.2 to 22.7) | Reversed: young adults now far lower |
| Quit ratio: Black NH vs White NH | −11.2 (−27.0 to 4.5) | −24.6 (−37.2 to −12.0) | 0.81 → 0.64 | −13.4 (−33.5 to 6.8) | Cessation gap widened; not yet significant |

- **Age adjustment does not explain the racial gap.** Age-adjusted, Black adults smoked at 22.2% vs 12.5% for White adults in 2021–2025.
- **Quit attempts (2011–2020) varied little by income or education**, at 46–58% across groups. Smokers 65 and older tried least (34–40%). Race-specific quit-attempt estimates rest on 24–48 smokers per period and are flagged as unreliable.
- **Relative vs absolute.** As overall smoking falls, absolute gaps can narrow while ratios hold or grow. Income is the clearest case: the gap shrank by about 4 points, but low-income adults now smoke at 3.8 times the high-income rate.

Full subgroup tables, including the flagged estimates, are Tables 6–9 in the repository.

## Opportunities for intervention

Half of Polk's roughly 45,000 adult smokers live in households earning under $50,000, and half have no education beyond high school. Help with *staying quit*, not motivation to try, is the clearest gap. The table shows where the risk (prevalence) and the volume (share of all smokers) sit, pooled 2021–2025.

| Group (Polk, 2021–2025) | Share of adults (%) | Share of smokers (%) | Smoking prevalence (%) | Est. smokers per year |
| --- | --- | --- | --- | --- |
| Household income under $25k | 9.8 | 21.4 | 27.8 | 9,600 |
| Household income $25k–<50k | 21.1 | 29.2 | 17.6 | 13,100 |
| High school graduate | 25.9 | 39.2 | 19.2 | 17,500 |
| Less than high school | 7.0 | 13.5 | 24.7 | 6,000 |
| Ages 35–64 | 49.8 | 62.6 | 15.4–16.6 | 28,000 |
| Frequent mental distress (14+ days) | 15.9 | 28.5 | 22.9 | 12,700 |
| Black, non-Hispanic | 6.7 | 11.4 | 21.7 | 5,100 |
| Men | 49.0 | 56.2 | 14.6 | 25,100 |

Estimated counts are rounded and slightly low, because about 5% of respondents could not be placed in a county.

1. **Make cessation treatment easy to reach in lower-income settings.** Lower-income and less-educated adults hold over half the smokers and quit least (quit ratio 50% at under $25k vs 76% at $75k+). Natural channels include safety-net clinics, Medicaid managed-care plans, employers of hourly workers, and housing and social-service programs.
2. **Close the Black–White gap.** Black adults are 7% of Polk adults but 11% of smokers, and their rate has not fallen since 2011. Black smokers appear to try to quit at least as often as White smokers (small samples), but far fewer succeed (quit ratio 43% vs 68%). Statewide in 2023, 81% of Black smokers usually smoked menthol cigarettes, versus 24% of White smokers. That points to culturally tailored, community-partnered cessation support and attention to menthol products.
3. **Treat tobacco in behavioral-health care.** Adults with frequent mental distress smoke at twice the rate of other adults and make up 29% of smokers. Routine tobacco treatment in mental-health and substance-use services reaches a large share of smokers.
4. **Reach middle-aged, long-term smokers through clinical touchpoints.** Ages 35–64 hold 63% of smokers, and smoking among 55–64-year-olds barely moved (17% to 16%). Primary care, employer wellness programs and lung-cancer-screening referral are natural entry points.
5. **Protect the young-adult gain.** Smoking among 18–24-year-olds fell from 24% to 5%. Prevention should hold that line; e-cigarette use was not analyzed here.
6. **Restore the measurement.** Iowa has not fielded the BRFSS quit-attempt question since 2020. Adding the Tobacco Cessation module back, or a state-added equivalent, would let Polk track quit attempts directly.

## Technical appendix

Every number in this report is produced by one notebook, `analysis/polk_brfss_analysis.ipynb`, which runs end to end in about 30 seconds in Google Colab. A helper module, `analysis/brfss_polk.py`, contains every estimator in readable form.

### A1. Harmonization across 2011–2025

| Analysis variable | Definition | Source variables by year |
| --- | --- | --- |
| Current smoking | `_SMOKER3` 1–2 (every day / some days) vs 3–4 (former / never); 9 = missing | Same variable all years |
| Quit attempt | Current smokers only; `STOPSMK2` 1 = yes, 2 = no, 7/9 = missing | 2011–2020 core; 2021–2025 optional module, blank for all Iowa respondents |
| Quit ratio | Ever smokers only; `_SMOKER3` = 3 vs 1–2 | Same variable all years |
| Age | 18–24, 25–34, 35–44, 45–54, 55–64, 65+ | `_AGE_G` (imputed age, no missing) |
| Sex | Male / Female | `SEX` 2011–2017, `SEX1` 2018, `_SEX` 2019–2025 |
| Race/ethnicity | White NH, Black NH, Hispanic, Other or multiracial NH | `_RACEGR2` 2011–2012, `_RACEGR4` 2022, `_RACEGR3` other years |
| Household income | Under $25k, $25k–<50k, $50k–<75k, $75k+, Not reported | `INCOME2` 2011–2020; `INCOME3` 2021–2025 (codes 8–11 collapsed to $75k+) |
| Education | Less than HS, HS graduate, some college, college graduate | `_EDUCAG` |
| Frequent mental distress | 14+ of past 30 days with poor mental health | `MENTHLTH` (88 = none; 77/99 = missing) |
| Menthol use | Current smokers who usually smoke menthol | `MENTCIGS`, 2023 only |

### A2. County of residence

The numeric county fields (`CTYCODE1`/`CTYCODE2`, `_IMPCTY`) are hidden in every public file. The free-text county name `CPCOUNTY` is filled for 98–100% of respondents each year. It is converted to a FIPS code in four steps:

1. Normalize the text (lower case, letters only, drop "county").
2. Match it to one of the 99 county names.
3. Otherwise, match it to an alias list of abbreviations, phonetic spellings and Iowa cities ("pott", "lynn", "ankeny", "council bluffs"), to a typed FIPS code, or by fuzzy match (similarity ≥ 0.70).
4. Accept the match only if the respondent's `_REGION` equals that county's region in that year.

`_REGION` is derived by the state from the hidden county code, so it is an independent check. Ambiguous text resolves the same way; for example, "Des Moines" maps to Polk only when the respondent's region is Polk's.

- 84.7% matched a county name exactly. A further 10.8% matched through fuzzy, alias, prefix or FIPS rules, so 95.5% were assigned overall.
- 99.74% of exact-name matches agree with `_REGION`, which confirms the field records county of residence.
- Unassigned shares were 2.4–6.8% a year, mostly refusals, "don't know" or blanks. Unassigned respondents still count toward Iowa overall.
- Polk has 783–1,236 respondents a year.
- The full text-to-county crosswalk is saved for audit as `tableA1_county_text_crosswalk.csv`.

### A3. Weighting, variance and missing data

- **Weights.** All estimates use `_LLCPWT`, the combined landline–cell raking weight, which is used consistently in every year from 2011. CDC's switch to raking and cell-phone samples took effect in 2011, the first year of this series, so there is no weighting break inside it. All outcomes are core questions; the menthol item was asked of almost all 2023 smokers, so no version-specific weights are needed.
- **Variance.** Variance uses Taylor linearization with with-replacement PSUs within strata (`_STSTR`, `_PSU`). Subgroups are estimated as domains of the full design, which matches SAS PROC SURVEY, SUDAAN and R survey. Confidence intervals are logit-transformed. The estimator reproduces the independent `samplics` package to six decimal places (notebook section 11).
- **Pooling.** Pooled periods use year-specific strata and PSUs, with weights divided by the number of years.
- **Missing data.** Smoking status is missing for 0.4–5.2% a year; these respondents are excluded, following the CDC convention. Race/ethnicity and education are missing for under 2.5%, and income non-response (12–15%) is kept as its own category. No imputation is used.
- **Reliability.** Estimates with n < 50 or a relative standard error above 30% are flagged with an asterisk in the tables and drawn as hollow markers in the figures.

**External check.** The pipeline reproduces published statewide figures exactly: 18.1% current smoking in 2015 ([Iowa Department of Public Health](https://dnnaws.idph.state.ia.us/Portals/1/userfiles/115/surveillance%2C%20evaluation%20and%20statistics/iowa%20adult%20cig%20use%20among%20at%20risk%20populations%202015.pdf)) and 16.6% in 2018 ([Truth Initiative, citing CDC BRFSS](https://www.truthinitiative.org/research-resources/smoking-region/tobacco-use-iowa-2020)). This analysis estimates 18.1% and 16.6% for those years.

### A4. Trend, divergence and disparity models

Average annual change is the year coefficient from a survey-weighted linear probability model fitted to pooled years; odds ratios from the equivalent logistic model are in `table5_trend_tests.csv`. Divergence is the interaction in:

```latex
Y_{it} = \beta_0 + \beta_1\,\text{year}_t + \beta_2\,\text{Polk}_i + \beta_3\,(\text{Polk}_i \times \text{year}_t) + \varepsilon_{it}
```

The model is fitted among respondents in Polk or the comparison area, with a sandwich (linearized) variance. For the state comparison, Polk is compared with the rest of Iowa so the groups do not overlap. Disparity gaps are differences between two domains in the same pooled sample, with covariance-aware standard errors. Widening or narrowing is the difference in gaps between 2011–2015 and 2021–2025, treated as independent samples.

### A5. Sensitivity analyses

The results do not depend on how the groups or counties are defined:

| Analysis | Polk 2011–13 → 2023–25 | Nearby 2011–13 → 2023–25 | Other metro 2011–13 → 2023–25 |
| --- | --- | --- | --- |
| Main definitions | 19.5% → 11.9% | 17.7% → 10.3% | 20.1% → 11.9% |
| Narrow groups as originally listed (Nearby without Marion; Other metro = Linn, Johnson, Scott, Black Hawk) | 19.5% → 11.9% | 17.6% → 10.4% | 19.0% → 10.6% |
| Exact county-name matches only | 19.6% → 11.9% | 17.9% → 10.1% | 19.1% → 11.3% |

Age adjustment (2000 US standard population) barely changes Polk's rates (12.7% crude vs 12.8% adjusted, 2021–2025). It raises the state's rate (13.5% to 14.3%), because Iowa is older than Polk. Within Polk, age-adjusted subgroup rates (`table6b`) give the same ordering. The Black–White gap is similar after age adjustment (22.2% vs 12.5%).

### A6. Limitations

- **Self-report.** Smoking is self-reported and may be understated, especially where smoking is stigmatized.
- **County from free text.** Validation is strong, but about 5% of respondents could not be placed. County estimates are direct survey estimates from weights raked at the state level, not county-calibrated small-area estimates.
- **No quit attempts after 2020.** The quit ratio is a cumulative measure that also reflects age structure, cohort and migration. It is not a substitute for annual quit attempts.
- **Small subgroups.** Race-specific quit-attempt estimates in Polk rest on 24–48 smokers per period and are flagged. Asian, American Indian and multiracial adults are combined.
- **Nominal income.** Income categories are in nominal dollars; inflation moves households up categories over time, which can make income-specific trends look worse than they are.
- **Survey design changes.** Pandemic-era fieldwork (2020–2021) and the 2021 change to income categories may affect comparability. Results are cross-sectional and cannot show individual quitting.
- **Scope.** E-cigarettes, smokeless tobacco and secondhand smoke were not analyzed.

### A7. Recommendations for difference-in-differences and spatial work

1. **Get the county and ZIP codes.** Request restricted files with `CTYCODE`, `_IMPCTY` and ZIP code from Iowa HHS. That removes the text-matching step and allows sub-county work.
2. **Continuous difference-in-differences.** Build a county × year panel with an exposure measured in intensity, such as cessation-program spending per smoker, quitline referrals per 1,000 adults, tobacco-retailer density or local smoke-free policy coverage. Estimate event-study models with county and year fixed effects, and use estimators robust to staggered timing and heterogeneous effects (for example, Callaway–Sant'Anna or de Chaisemartin–D'Haultfœuille). The parallel pre-trends found here among Polk, its neighbors and the other metros support these comparisons.
3. **Inference with few treated units.** If Polk is the only treated county, use synthetic control with other Iowa counties as donors, or a wild cluster bootstrap, rather than conventional clustered errors.
4. **Small-area and spatial estimation.** Use multilevel regression and poststratification (the CDC PLACES approach) or Fay–Herriot models to get stable estimates for every county and Polk sub-areas. Then test spatial clustering (Moran's I) and add spatial random effects (BYM2).
5. **Keep cessation measurement continuous.** Field the Tobacco Cessation module or a state-added quit-attempt item every year, so the quit-attempt series restarts after its 2021–2025 gap.

### A8. Reproducing the analysis

- **Run it.** Open `analysis/polk_brfss_analysis.ipynb` in Google Colab and choose *Run all*. The first cell clones the repository, so the data in `data/` load automatically.
- **Outputs.** Tables are written to `analysis/outputs/tables/` (CSV) and figures to `analysis/outputs/figures/` (PNG).
- **Changing definitions.** Geographic groups are defined at the top of `brfss_polk.py`, and the notebook re-runs every table with any new definition.
- **Source documents.** Codebooks are in `code/` and questionnaires in `questions/`.

### Sources

- Iowa HHS, [BRFSS public-use data](https://hhs.iowa.gov/brfss-public-data): 2011–2025 files, codebooks and questionnaires, as listed in the repository README and mirrored in the [project repository](https://github.com/jsemprini/polk-brfss-test).
