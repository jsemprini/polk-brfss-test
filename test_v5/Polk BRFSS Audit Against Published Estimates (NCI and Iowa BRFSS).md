# Polk BRFSS: Audit Against Published Estimates (NCI and Iowa BRFSS)

Nov 30, 2026 · @Jason Semprini

## Verdict

**The analysis is on the right track.** The v3 and v4 primary estimates are identical, and the final v5 notebook reproduces them to the last decimal, so one verdict covers all three.

- **State level: matches the published estimates.** 55 of 57 published Iowa BRFSS values are reproduced to within 0.1 point, 54 of them exactly. That covers every sex, age, race, education and income group in the state's 2022 and 2023 briefs. The two differences are small and accounted for (Section 3).
- **County level: same ordering as NCI, at a level about 2 points higher, as expected.** Across 61 counties with at least 100 respondents, direct BRFSS and NCI's model-based estimates for 2021–2023 correlate at r = 0.95. Direct values run about 2 points higher, the expected effect of NCI's adjustment toward the National Health Interview Survey (NHIS).
- **Polk: same position in both sources.** Polk is 13.6% direct vs 11.4% NCI, an offset like the state's (14.4% vs 12.5%). Both put Polk below Iowa overall and above its nearby counties.
- **NCI's sex-specific county values are not a usable benchmark.** In 20 of 99 counties they are inconsistent with NCI's own both-sexes value. For Polk they reverse the male–female pattern seen in about 2,800 Polk respondents (Section 6).
- **Not checked: trends.** NCI's earlier periods (2011–2013 to 2017–2019) could not be retrieved, so the decline since 2011 could not be compared (Section 7).

## What was compared

The checks use two kinds of published estimate, and each tests something different.

| Source | Method | Tests |
| --- | --- | --- |
| [Iowa BRFSS Brief 2022](https://publications.iowa.gov/46848/7/2022%20BRFSS%20Survey%20Findings%20Brief.pdf), [2023](https://hhs.iowa.gov/media/15344/download) and other state publications | Direct BRFSS estimates from the same files | Variable coding, weights, design, subgroup definitions. These should match exactly. |
| [NCI small area estimates, current smoking](https://sae.cancer.gov/nhis-brfss/estimates/current-smoking.html?geo=IA&year=11_13), via [State Cancer Profiles](https://statecancerprofiles.cancer.gov/risk/index.php?topic=smoke&risk=v19&race=00&sex=0&datatype=1&statefips=19&type=risk&sortVariableName=default&sortOrder=desc&output=1) | Model combining BRFSS, NHIS and county covariates (2021–2023) | County assignment and county-level ordering. Levels should differ. |

**Why NCI values should sit below direct BRFSS.** NCI's model adjusts BRFSS for telephone noncoverage and nonresponse using NHIS, and NHIS has historically measured lower adult smoking than BRFSS. The model also pulls counties with little sample toward a demographic prediction ([NCI limitations page](https://sae.cancer.gov/nhis-brfss/limitations.html)), which narrows the spread of county values. So the test is whether counties fall in the same order, not whether the numbers are equal.

**How the direct county values were made.** Respondents from 2021–2023 were pooled (weights divided by 3), with county taken from the typed county name as in the main analysis. Each county's estimate, 95% CI and sample size were then set beside NCI's value, for both sexes, men and women.

## Iowa BRFSS publications: 55 of 57 values reproduced

The state briefs use the same files, so they test the analysis's coding and weights directly. Every value in the 2022 and 2023 briefs was recomputed with the brief's own groups: 7 age bands, 5 race groups, 4 education levels and 6–7 income bands. All 51 subgroup values match exactly except one, which differs by 0.1 point (age 25–34 in 2022: 17.7% published, 17.8% here). The confidence intervals also agree. For 2022, all adults: 13.8–15.7 published vs 13.8–15.8 here (the analysis uses logit intervals).

| Year | Measure | Group | Published (%) | This analysis (%) | Source |
| --- | --- | --- | --- | --- | --- |
| 2024 | Current smoking | All adults | 12.9 | 12.9 | [America's Health Rankings](https://www.americashealthrankings.org/explore/measures/Smoking/IA) |
| 2023 | Current smoking | All / men / women | 13.7 / 14.9 / 12.6 | 13.7 / 14.9 / 12.6 | [Iowa BRFSS Brief 2023](https://hhs.iowa.gov/media/15344/download) |
| 2023 | Quit attempt, current smokers | All | 47.2 | 46.8 | [Iowa BRFSS Brief 2023](https://hhs.iowa.gov/media/15344/download) |
| 2022 | Current smoking | All / men / women | 14.7 / 16.6 / 12.9 | 14.7 / 16.6 / 12.9 | [Iowa BRFSS Brief 2022](https://publications.iowa.gov/46848/7/2022%20BRFSS%20Survey%20Findings%20Brief.pdf) |
| 2022 | Quit attempt, current smokers | All | 43.8 | 43.8 | [Iowa BRFSS Brief 2022](https://publications.iowa.gov/46848/7/2022%20BRFSS%20Survey%20Findings%20Brief.pdf) |
| 2018 | Current smoking | All adults | 16.6 | 16.6 | [Iowa adult tobacco brief](https://hhs.iowa.gov/media/11502/download) |
| 2015 | Current smoking | All adults | 18.1 | 18.1 | Iowa Dept. of Public Health (cited in v3) |
| 2011 | Current smoking | All adults | 20.1 | 20.4 | [Iowa adult tobacco brief](https://hhs.iowa.gov/media/11502/download) |

The two differences:

- **2023 quit attempts (0.4 point): a weighting choice.** The brief's 47.2%, and its count of 142,072 smokers who tried to quit, are reproduced exactly with the final weight `_LLCPWT` on questionnaire versions 1–2. The analysis instead uses combined version weights, the CDC method for an item carried on more than one version. This was already a sensitivity row in Table 11, and it changes no conclusion.
- **2011 smoking (0.3 point): unexplained.** Neither the landline weight nor the `_RFSMOK3` flag gives 20.1%. The same brief's 2018 value matches exactly, so this is likely a difference in that brief's 2011 inputs. It affects no comparison in the analysis.

The 2022 quit-attempt match confirms the post-2020 crosswalk for that year: the state-added item `SACUQ2`, asked of Form A respondents. In 2022 the percentage is the same under either weight, so the match does not discriminate between weights.

## NCI county estimates, both sexes: same order, about 2 points apart

&#91;embedded content: Iowa BRFSS 2021–2023, pooled and weighted, county from the typed county name; NCI State Cancer Profiles 2021–2023 model-based estimates (final\_v5 table12)\]

The county values agree closely in order, and the level gap is the size NCI's method predicts. Agreement is weaker for the sex-specific values (Section 6).

| Counties with at least 100 respondents | Both sexes | Men | Women |
| --- | --- | --- | --- |
| Counties | 61 | 25 | 28 |
| Correlation, direct vs NCI | 0.95 | 0.87 | 0.69 |
| Average gap, direct minus NCI (points) | +2.3 | +2.0 | +2.0 |
| Spread of county values, SD in points (direct / NCI) | 4.6 / 2.6 | 4.8 / 2.9 | 5.3 / 3.3 |
| NCI value inside the direct 95% CI | 92% | 96% | 82% |

The gap is not constant. It averages −0.4 points in counties where direct smoking is 12% or lower, +1.5 at 12–16%, and +4.3 above 16%. That pattern is NCI's smoothing: the model pulls high-smoking counties toward the state pattern, which also explains why NCI's county values spread about half as much as the direct ones.

## Polk and the comparison groups: same position in both sources

Both sources put Polk below Iowa overall and above its nearby counties. Polk's gap from NCI, 2.2 points, is close to the statewide gap of 1.9. Polk is 0.8 points below Iowa in the direct estimates and 1.1 below in NCI's. Defining Polk by the state's county raking group (`_LLCPM13`) instead of the typed county name changes the direct estimate by 0.3 points.

The one difference in emphasis is Polk against the other metro counties. The direct estimates put them level (13.6% vs 13.8%). NCI puts Polk 1.1 points lower, because NCI pulls the high-smoking metros, Woodbury and Pottawattamie, down more than Polk.

| Area, current smoking 2021–2023 | Respondents | Direct % (95% CI) | NCI % | Direct minus NCI |
| --- | --- | --- | --- | --- |
| **Polk County** | 2,814 | 13.6 (12.1–15.4) | 11.4 | +2.2 |
| Polk, raking-group definition | 2,980 | 13.9 (12.3–15.6) | 11.4 | +2.5 |
| **Nearby counties** | 1,968 | 10.9 (9.4–12.7) | 10.4† | +0.5 |
| Dallas | 485 | 6.0 (4.0–9.0) | 6.8 | −0.8 |
| Story | 508 | 8.2 (5.9–11.4) | 7.9 | +0.3 |
| Warren | 266 | 8.2 (5.2–12.7) | 9.7 | −1.5 |
| Madison | 124 | 10.4 (5.5–18.7) | 11.9 | −1.5 |
| Marion | 198 | 17.4 (11.8–24.7) | 15.4 | +2.0 |
| Boone | 155 | 17.6 (11.3–26.3) | 14.6 | +3.0 |
| Jasper | 232 | 20.6 (15.0–27.6) | 16.5 | +4.1 |
| **Other metro counties** | 8,019 | 13.8 (12.8–14.8) | 12.5† | +1.2 |
| Johnson | 993 | 8.8 (6.9–11.1) | 9.2 | −0.4 |
| Dubuque | 420 | 11.2 (8.0–15.4) | 11.9 | −0.7 |
| Linn | 1,334 | 13.3 (11.3–15.7) | 11.8 | +1.5 |
| Scott | 921 | 14.7 (12.1–17.7) | 14.1 | +0.6 |
| Black Hawk | 1,761 | 15.0 (12.7–17.6) | 13.1 | +1.9 |
| Woodbury | 1,933 | 17.3 (15.0–19.8) | 14.3 | +3.0 |
| Pottawattamie | 657 | 20.4 (17.2–24.1) | 16.6 | +3.8 |
| **Iowa overall** | 26,267 | 14.4 (13.8–14.9) | 12.5† | +1.9 |

† NCI posts no value for these groups or the state. Shown is the average of NCI's county values, weighted by each county's BRFSS adult population; treat it as approximate.

The ordering within each group is the same in both sources. In the nearby counties, Dallas, Story and Warren are lowest and Jasper is highest. Among the metros, Johnson is lowest and Woodbury and Pottawattamie are highest.

## NCI's sex-specific county values: not usable for Polk

NCI's posted male and female county estimates are not consistent with its own both-sexes estimates, and for Polk they reverse the sex pattern in the BRFSS data. The final report therefore uses direct BRFSS for every sex-specific result. Those direct estimates match the state briefs' male and female values exactly (Section 3).

**The inconsistency.** A county's both-sexes rate is a weighted average of its male and female rates, so it must lie between them. In NCI's 2021–2023 posting it lies outside that range in 20 of 99 counties. The sex-specific values appear to be modelled separately and not reconciled with the total.

| County, current smoking 2021–2023 | Direct BRFSS % (95% CI, n) | NCI % (95% CI) |
| --- | --- | --- |
| Polk, men | 16.5 (14.1–19.2, n = 1,365) | 10.5 (8.8–12.4) |
| Polk, women | 10.9 (9.0–13.2, n = 1,449) | 14.1 (12.2–16.1) |
| Polk, both sexes | 13.6 (12.1–15.4) | 11.4 (9.7–13.2) |
| Warren, men | 7.6 (n = 130) | 10.6 (6.4–15.6) |
| Warren, women | 8.8 (n = 136) | 18.9 (17.0–20.9) |
| Warren, both sexes | 8.2 (5.2–12.7) | 9.7 (6.5–13.7) |

- **Polk is reversed.** NCI has women above men. Direct BRFSS has men above women by about 5.5 points, on about 1,400 respondents of each sex. NCI's male value lies well outside the direct interval. For NCI's three Polk values to fit together, women would have to be only 25% of Polk adults.
- **Statewide, men smoke more in every source.** The 2022 and 2023 briefs show men above women (16.6% vs 12.9%; 14.9% vs 12.6%). NCI's own county values show men higher in 86 of 99 counties (one tie). In the direct data, men are higher in 7 of the 9 counties with at least 500 respondents.
- **Warren is implausible.** NCI's female value (18.9%) is double its both-sexes value. Its interval is narrower than Polk's, although Warren has about a tenth of Polk's sample.

One possible explanation for Polk is that its male and female labels are swapped in the posting. Swapped, they would read men 14.1% and women 10.5%, each about 2 points below direct, the usual offset. That cannot be confirmed from here. Worth raising with the State Cancer Profiles team before anyone cites these values.

## What could not be checked, and how to add it

**The trend since 2011 is not benchmarked.** The link you sent opens NCI's 2011–2013 view. NCI also posts 2014–2016 and 2017–2019 there. Those pages draw their tables with JavaScript, so the values could not be retrieved here. State Cancer Profiles, which served the 2021–2023 values, offers only the latest period. NCI's model-based county smoking estimates are also distributed through the [SEER\*Stat county attributes database](https://seer.cancer.gov/seerstat/variables/countyattribs/static.html), another possible route to the earlier periods.

To add a period, no code changes are needed:

1. On the [NCI current-smoking page](https://sae.cancer.gov/nhis-brfss/estimates/current-smoking.html?geo=IA&year=11_13), choose Iowa, the period and county level, then export or copy the table. Repeat for men and women if wanted.
2. Append the rows to `final_v5/reference/nci_sae_county_2021_2023.csv`. Use the same columns: `period` written as `2014-2016`, `sex` as Both/Male/Female, then county, fips, nci\_pct, nci\_lcl, nci\_ucl, source.
3. Rerun Section 12. Every table in it loops over the periods in the file, and the direct estimates are computed for whatever years each period covers.

With 2011–2013 added, the check would show whether NCI also has Polk's smoking falling by about a third since the early 2010s. Former-smoking estimates from the same NCI site could be added the same way as a rough check on the quit ratio. NCI publishes no county quit-attempt estimates.

## v3, v4 and v5 give the same numbers

The benchmarks above apply to all three versions. audit\_v4 reproduced v3's primary estimates with a maximum difference of 0.0. The final v5 notebook runs v3's Sections 1–11 unchanged. All 24 of its v3 output tables match the uploaded v3 tables exactly, and the independent `samplics` check still agrees to six decimals. The only v3 table that changed is the published-benchmark table, which grew from 2 rows to 57.

| Item | Where in final\_v5 |
| --- | --- |
| NCI 2021–2023 county values, both sexes, men and women (297 rows) | `reference/nci_sae_county_2021_2023.csv` |
| Code for every check in this audit | Notebook Section 12 |
| Published-value comparison | `outputs/tables/tableA5_published_benchmarks.csv` |
| County comparison, agreement summary, key counties, groups, sex coherence | `outputs/tables/table12*.csv` |
| Scatter of direct vs NCI by sex | `outputs/figures/fig7_nci_vs_direct.png` |

## Sources

- [NCI Small Area Estimates, current smoking (Iowa)](https://sae.cancer.gov/nhis-brfss/estimates/current-smoking.html?geo=IA&year=11_13) and [limitations](https://sae.cancer.gov/nhis-brfss/limitations.html)
- [State Cancer Profiles, Iowa counties, current smoking 2021–2023](https://statecancerprofiles.cancer.gov/risk/index.php?topic=smoke&risk=v19&race=00&sex=0&datatype=1&statefips=19&type=risk&sortVariableName=default&sortOrder=desc&output=1): both sexes, plus `sex=1` (men) and `sex=2` (women), retrieved 30 Nov 2026
- [Iowa BRFSS Brief: 2022 Survey Findings](https://publications.iowa.gov/46848/7/2022%20BRFSS%20Survey%20Findings%20Brief.pdf) and [2023 Survey Findings](https://hhs.iowa.gov/media/15344/download)
- [Iowa adult tobacco use brief, BRFSS 2011–2018](https://hhs.iowa.gov/media/11502/download)
- [America's Health Rankings, Smoking in Iowa (BRFSS 2024)](https://www.americashealthrankings.org/explore/measures/Smoking/IA)
