# Polk County BRFSS audit and corrected findings

[Open the notebook in Colab](https://colab.research.google.com/github/jsemprini/polk-brfss-test/blob/main/audit_v2/Polk_BRFSS_Audit_and_Corrected_Analysis.ipynb)

This additive audit reproduces the 17 original CSV tables and corrects the analysis of Iowa BRFSS 2011–2025. The most consequential correction is recovery of state-added cigarette quit-attempt questions in **all five years after 2020**. The original `test_v1/` files are preserved.

## Findings

- Polk smoking declined from 19.5% in 2011–2013 to 11.9% in 2023–2025.
- In 2021–2025, smoking prevalence was 12.7% in Polk, 10.5% in the nearby comparison set, 13.1% in selected other metro counties, and 13.5% statewide.
- Past-year quit attempts among current smokers were 46.0% in Polk in 2021–2025 (95% CI 39.9%–52.2%). The earlier claim that these data were unavailable is incorrect.
- Recent income, education, and Black–White smoking differences remain. Evidence of changes in disparities is more limited; the education-gap narrowing does not pass the specified multiple-testing adjustment.
- These are descriptive repeated cross sections. Former-smoker share does not measure quit-attempt success, and no policy effect is identified.

## Read the reports

| Deliverable | PDF | Editable Word | GitHub text |
|---|---|---|---|
| Audit report | [PDF](reports/Polk_BRFSS_Audit_Report.pdf) | [DOCX](reports/Polk_BRFSS_Audit_Report.docx) | [Markdown](reports/Polk_BRFSS_Audit_Report.md) |
| Corrected findings and technical appendix | [PDF](reports/Polk_BRFSS_Corrected_Findings.pdf) | [DOCX](reports/Polk_BRFSS_Corrected_Findings.docx) | [Markdown](reports/Polk_BRFSS_Corrected_Findings.md) |
| One-page highlights | [PDF](reports/Polk_BRFSS_One_Page_Brief.pdf) | [DOCX](reports/Polk_BRFSS_One_Page_Brief.docx) | [Markdown](reports/Polk_BRFSS_One_Page_Brief.md) |

## Reproduce

In Colab, open the notebook and run all cells. The setup checks all input hashes and installs the recorded dependencies. A fresh checkout is created when necessary. Locally, from the repository root:

```bash
python -m pip install -r audit_v2/requirements.txt
python audit_v2/replicate_original.py
python audit_v2/brfss_audit.py
python audit_v2/build_reports.py
```

The first script adapts only the original notebook's filesystem setup and compares its tables against the committed original results archive. The analysis helper generates all corrected result tables and figures and stops on validation failure. The report helper regenerates DOCX, PDF and Markdown from the same content blocks and saved results. `execute_notebook.py` can execute and capture every notebook cell locally without a kernel socket; that local execution does not claim a Colab-host test.

All source data, codebooks, questionnaires and baseline outputs come from this GitHub repository at input commit `9221552b25ce50c35b1688181a89643bb7953d43`. **Zenodo is not used.** `input_manifest.json` pins the source bytes, and the analysis refuses changed input datasets. When sources change, audit the new release and update the manifest deliberately.

## Corrected quit-attempt crosswalk

| Survey years | Source field | Weight | Eligibility |
|---|---|---|---|
| 2011–2020 | STOPSMK2 | _LLCPWT | Full sample, smokers as a domain |
| 2021 | SATQ21 | _LLCPWT | Full sample, smokers as a domain |
| 2022 | SACUQ2 | _LCPWTV1 | Form A, smokers as a domain |
| 2023 | SACUQ2 | _LLCPWT | Both forms, smokers as a domain |
| 2024 | SACUQ2 | _LCPWTV2 | Form B, smokers as a domain |
| 2025 | SATQ1 | _LLCPWT | Full sample, smokers as a domain |

The year-specific questionnaire wording and eligible response patterns support this crosswalk. Exact evidence paths and PDF pages are recorded in `outputs/tables/questionnaire_evidence.csv`. Source names must not be treated as having a constant meaning across years.

## Survey and geographic methods

The full eligible survey design is retained for domain estimation, with annual strata and PSUs nested in year. Ratios and weighted regressions use Taylor-linearized variance. Singleton PSU strata use grand-mean centering, with certainty handling as a sensitivity. Proportion intervals are logit-transformed with design degrees of freedom. Pooled ratios are population-weighted period averages.

County names are reconstructed conservatively from `CPCOUNTY`, with a year-specific `_REGION` consistency check. Ambiguous candidates are left unassigned. The primary rule assigns 92.3% of records, compared with 95.5% under the original permissive rule. This is not a validated county accuracy rate. Statewide estimates retain county-unknown records. Known-other-county comparisons exclude them.

Primary nearby set: Boone, Dallas, Jasper, Madison, Marion, Story, Warren. Selected other metros: Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott, Woodbury. These are explicit comparison sets rather than an exhaustive metropolitan classification. Alternative lists from the request are included.

## Outputs and checks

- `annual_estimates.csv`: weighted and raw prevalence, 95% CI, n, events, Kish effective n, reliability flag and weighted denominator.
- `period_estimates.csv`, `study_population.csv`, `polk_subgroups.csv`: pooled descriptions, disparities and age standardization.
- `trend_tests.csv`, `geography_contrasts.csv`, `disparity_gap_changes.csv`: descriptive slopes, covariance-aware gaps, exploratory p and BH q values.
- `sensitivity_estimates.csv`, `quit_weight_sensitivity.csv`, `singleton_sensitivity.csv`: material analytic choices.
- `quit_nonresponse_bounds.csv`, `missingness.csv`: nonresponse and worst-case identification ranges, which are not sampling confidence intervals.
- `county_crosswalk.csv`, `county_margin_proxy_audit.csv`: county assignment audit and a corroborating raking-group proxy sensitivity.
- `original_replication_comparison.csv`, `independent_validation.csv`: exact table reproduction and independent package comparisons.
- `run_metadata.json`: source commit, sample counts, package versions and structural check results.
- Figures are supplied in PNG, SVG and PDF under `outputs/figures/`.

Reliability flags use analyst-selected thresholds: denominator n or Kish effective n below 50, RSE above 30%, or a boundary estimate. They are not a declaration of an official CDC publication standard. Primary intervals are nominal; BH q values are provided separately for exploratory disparity tests.
