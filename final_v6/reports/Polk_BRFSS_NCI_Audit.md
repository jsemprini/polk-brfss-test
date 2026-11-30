# Independent NCI benchmark audit

Polk BRFSS v3/v4 estimates and the submitted test_v5 benchmark | November 30, 2026

Overall conclusion: the direct BRFSS estimates are broadly on the right track. The submitted v5 NCI reference values are transcribed correctly, and all 38 v5 result tables reproduce. Important corrections concern benchmark coverage, the statewide comparator, interpretation of model differences and the uploaded execution paths.

| Audit question | Finding |
| --- | --- |
| Did the 297 v5 NCI values match the official map? | Yes: all point estimates and both CI limits match exactly. |
| Was the requested 2011–2013 period checked in v5? | No. Added all four comparable NCI periods. |
| Was v5’s Iowa NCI value the official state estimate? | No. Its respondent-weighted county average was 12.5%; the published state estimate is 13.9% for 2021–2023. |
| Do both-sexes series broadly agree? | Yes directionally, with expected method differences; this is not exact independent validation. |
| Do the sex-specific discrepancies prove NCI error? | No. Posted values are verified; their lack of arithmetic coherence and disagreement require caution. |
| Does the uploaded v5 notebook run without adaptation? | No. It looks for a reference/ subfolder that was not uploaded, and its badge points to final_v5 rather than test_v5. |

The raw BRFSS data continue to come from GitHub. NCI is the explicitly requested published benchmark. No Zenodo source is used. Original folders and source files remain unchanged.

# Matched-period findings for Polk and Iowa

| Period | Polk direct % (CI) | Polk NCI % (CI) | Iowa direct % (CI) | Iowa NCI % (CI) |
| --- | --- | --- | --- | --- |
| 2011-2013 | 19.5 (17.5 to 21.7) | 21.4 (17.3 to 26.2) | 19.3 (18.6 to 20.0) | 19.7 (17.2 to 22.6) |
| 2014-2016 | 18.1 (16.0 to 20.5) | 16.3 (13.3 to 19.7) | 17.8 (17.0 to 18.5) | 18.6 (16.7 to 20.6) |
| 2017-2019 | 16.2 (14.8 to 17.8) | 14.8 (12.1 to 17.9) | 16.7 (16.1 to 17.2) | 15.4 (13.4 to 17.7) |
| 2021-2023 | 13.6 (12.1 to 15.4) | 11.4 (9.7 to 13.2) | 14.4 (13.8 to 14.9) | 13.9 (12.2 to 15.7) |

Polk’s direct estimate is 19.5% in 2011–2013 and 13.6% in 2021–2023; the corresponding NCI estimates are 21.4% and 11.4%. Both series decline, although their levels and amount of change differ. Neither series should be forced to match the other.

For 2021–2023, both-sexes county estimates among 61 counties with at least 100 direct observations have Pearson r=0.949 and Spearman r=0.952. Their mean direct-minus-NCI difference is 2.3 points. The two CIs overlap in all these counties.

This strong county ordering is useful reassurance. It does not establish unbiasedness or validate every SE: NCI also uses BRFSS, and its model smooths direct estimates using NHIS and county characteristics. CI overlap is descriptive and does not test equality.

V5 states that NHIS adjustment makes NCI values lower as an expected general pattern. The early-period results show why this should not be assumed: direct-minus-NCI differences can be negative or positive. The correct interpretation is an observed difference between methods, not a predetermined adjustment.

No NCI window includes 2024 or 2025. The final report aligns years and uses the published Iowa state series. The full 1,200-row comparison is in nci_comparison_all_periods.csv.

# Verified sex values and the limit of coherence checks

| 2021–2023 Polk | Direct BRFSS % (CI) | NCI published % (CI) |
| --- | --- | --- |
| Both | 13.6 (12.1 to 15.4) | 11.4 (9.7 to 13.2) |
| Male | 16.5 (14.1 to 19.2) | 10.5 (8.8 to 12.4) |
| Female | 10.9 (9.0 to 13.2) | 14.1 (12.2 to 16.1) |

V5 correctly flags 20 of 99 counties in 2021–2023 where the both-sexes point estimate falls outside the male–female range. The corresponding counts are 10 in 2011–2013, 16 in 2014–2016 and 52 in 2017–2019. These counts reproduce from the official map fields.

This is numerical non-coherence if the values are treated as components of one weighted mixture. It does not by itself demonstrate an NCI data error: the published model summaries need not have been estimated with an arithmetic recombination constraint. This audit verifies what is posted but cannot identify why the model outputs differ. Model specification or a publication problem would need to be resolved with NCI documentation beyond these summaries.

Likewise, a narrower model CI in a smaller county is not proof of an error; model precision can reflect covariates and information borrowed from other areas rather than only that county’s direct sample. Reversing the direct sex ordering is a discrepancy to investigate, not an automatic reason to delete a published estimate.

The final report retains all sex-specific benchmark comparisons transparently. Direct survey estimates remain the basis of the sex-specific intervention discussion, with the NCI discrepancy disclosed. It does not claim that NCI verifies the Polk male–female difference.

The 297 stored 2021–2023 values have zero difference from the current map-service point estimates and CI limits. Fields are explicitly named by sex. No sex-label swap or rounding correction was required.

# Corrections to the benchmark and execution workflow

## Use the published state comparator

V5 averages NCI county estimates using weighted respondents with text-assigned counties and observed smoking. For 2021–2023 this produces Iowa values of 12.5% overall, 13.6% for men and 11.9% for women. The actual published state estimates are 13.9%, 14.9% and 12.6%. The county average is not the official state estimate, even if the reference county values are correct.

The corrected comparison queries the separate NCI state tables. Analysis-specific nearby and metro group averages are not presented as official NCI estimates. Their direct BRFSS group estimates remain available.

## Fix the supplied layout

The uploaded NCI CSV sits at test_v5/nci_sae_county_2021_2023.csv. The notebook searches for reference/nci_sae_county_2021_2023.csv next to its helper, so no candidate passes and setup raises StopIteration. Its badge also links to the absent final_v5 folder. The reproduction adapts input/output paths only; the new notebook names final_v6 and its helper explicitly.

## Preserve the accepted estimator correction

The v5 helper retains the old post_slope row with missing SE/CI/p. The final helper incorporates the accepted v4 covariance contrast, and the sex-specific segmented results expose complete uncertainty. Primary smoking and quit-attempt point estimates are unchanged.

Mandatory independent-package checks replace the broad catch-and-skip behavior. Six matched means/SEs pass. All 38 v5 CSV tables reproduce at rtol=1e-10 and atol=1e-12 after the path adapters. The expanded published benchmark table is intentionally different from v3’s shorter benchmark table.

# Review of the uploaded narrative reports

The additional v5 audit and findings documents were checked against the same source tables and the newly retrieved NCI data. Their broad intervention priorities are retained. The following statements need correction or qualification.

| Source statement | Verified correction |
| --- | --- |
| NCI audit, page 6: no NCI state value is posted | NCI publishes a separate Iowa state estimate. For 2021–2023 it is 13.9%, not the 12.5% approximate county average. Polk is 2.5 points lower than the published state value, not 1.1. |
| NCI audit: county ordering is the same within groups | Ordering is close, not identical. Direct Boone 17.6% exceeds Marion 17.4%; NCI Boone 14.6% is below Marion 15.4%. Black Hawk and Scott also reverse order. |
| Findings, page 5: high attempts imply a gap in staying quit | The attempt denominator includes only current smokers and excludes successful recent quitters. The data do not identify this mechanism. |
| Findings: approximately 44,700 Polk adults smoke | This is the weighted total within the reconstructed text domain. Use it with that qualification; it is not an independently verified official county population count. |
| Findings: clinic records as a practical quit-data source | Clinic records can inform service users and barriers. They do not directly replace a representative population survey for sex-by-group quit-attempt prevalence. |

The 54 exact matches and 55 matches within 0.1 point out of 57 Iowa publication comparisons reproduce computationally. The 2011 difference remains unexplained. The independent external-data verification in this audit focuses on the NCI map; the Iowa comparison arithmetic is not a new source-by-source verification of every cited publication.

Reviewed documents: Polk BRFSS Audit Against Published Estimates (NCI and Iowa BRFSS), 9 pages; Smoking and Quit Attempts in Polk County, 2011–2025 Who to Reach, 10 pages. Both are preserved in test_v5 at input snapshot a3620793e732ebbc1d41990f5fbdc9c83425de80.

# Evidence, sample planning and audit closure

## Evidence retained

Cached raw replies cover 99 counties and Iowa statewide, three sex categories and four periods: 1,200 comparison records. Provenance records the exact table IDs, query fields, source URLs and hashes. It is possible to rerun the audit from the cache without using the interactive map.

## Sample-size planning refinements

V5’s Kish calculations are reasonable weight-only approximations. Household PSUs do not eliminate the effects of stratification, so they are not complete survey design effects. The final planning uses marginal full-design effects to project cell factors and provides the Kish and fixed-factor alternatives.

Precision targets also enforce the analyst minimum effective n and RSE screen. This matters for low-prevalence groups where a ±5-point interval alone may have poor relative precision. No sex-by-demographic prevalence is calculated. Raw counts and projected requirements are reported separately, and long equivalent pooling windows are not recommendations.

## Closure

The NCI check supports the broad smoking trajectory without proving equality of methods or resolving every sex-specific discrepancy. The final findings focus on intervention priorities, include sex-specific results with uncertainty, and give concrete precision-based sample requirements. All new work is under final_v6.

Input snapshot a3620793e732ebbc1d41990f5fbdc9c83425de80. Files: reproduce_v5.py, retrieve_nci.py, brfss_v6.py, analysis_v6.py, Polk_BRFSS_Final_v6.ipynb, reference/nci_provenance.json and outputs/validation.json. Sources: NCI current-smoking map and methodology page; GitHub test_v3, audit_v4, test_v5 and repository raw BRFSS files.
