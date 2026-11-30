# Polk County smoking and quit attempts: final report and NCI audit

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jsemprini/polk-brfss-test/blob/main/final_v6/Polk_BRFSS_Final_v6.ipynb)

November 30, 2026. This folder adds the requested NCI benchmark audit, sex-specific trends, precision-based sample planning, and a final report focused on intervention priorities. All earlier versions are preserved. BRFSS data, codebooks and questionnaires come from this GitHub repository; NCI is the explicitly requested external published benchmark. No Zenodo source is used.

## Read the results

| Deliverable | Formats |
| --- | --- |
| Final findings, figures, tables and technical appendix | [PDF](reports/Polk_BRFSS_Final_Findings.pdf) · [Word](reports/Polk_BRFSS_Final_Findings.docx) · [Markdown](reports/Polk_BRFSS_Final_Findings.md) |
| Separate independent NCI benchmark audit | [PDF](reports/Polk_BRFSS_NCI_Audit.pdf) · [Word](reports/Polk_BRFSS_NCI_Audit.docx) · [Markdown](reports/Polk_BRFSS_NCI_Audit.md) |
| One-page intervention highlights | [PDF](reports/Polk_BRFSS_One_Page_Brief.pdf) · [Word](reports/Polk_BRFSS_One_Page_Brief.docx) · [Markdown](reports/Polk_BRFSS_One_Page_Brief.md) |
| Executable workflow | [Notebook](Polk_BRFSS_Final_v6.ipynb) · [Tables](outputs/tables) · [Figures](outputs/figures) |

## Main findings

- **Published cross-check:** All 297 v5 NCI point estimates and both CI limits match the official map service. The comparison now includes 2011–2013, 2014–2016, 2017–2019 and 2021–2023. Both NCI and direct estimates show a broad smoking decline. Polk in 2021–2023 is 13.6% direct versus 11.4% NCI; Iowa is 14.4% direct versus 13.9% NCI.
- **Concrete benchmark correction:** v5's Iowa NCI value of 12.5% was a respondent-weighted average of county model estimates. It was not the published statewide estimate of 13.9%. The final comparison uses NCI's separate state tables.
- **Sex-specific smoking:** Polk men declined from 22.8% to 13.0%, women from 16.7% to 10.9%, between 2011–2013 and 2023–2025. Recent 2021–2025 smoking is 14.6% for men and 10.9% for women. Recent quit attempts are 46.3% and 46.9%, respectively, with wide CIs.
- **Intervention priorities:** Lower income, high school education or less, Black adults, frequent mental distress, and ages 55–64 merit attention for different combinations of burden, slow improvement, quit attempts and reach. Statistical significance does not determine inclusion.
- **Finer stratification:** No sex-by-demographic outcome prevalences are estimated. Only counts, weights and marginal planning rates are used. For smoking within Black adults, the five-year sample has 162 men/154 women versus projected needs of 525/586 for ±5-point precision. Most demographic groups have too few valid smoker responses for precise quit-attempt estimates by sex.

## Reproduce

Run all cells in Colab using the badge, or from the repository root:

```bash
python -m pip install -r final_v6/requirements.txt
python final_v6/execute_notebook.py
```

The notebook first reproduces all 38 submitted v5 tables after adapting only its broken input/output paths. It then regenerates the accepted core analysis, independent package checks, NCI comparison, sex-specific estimates, sample planning, targeting matrix, figures and reports. Local execution uses in-process IPython and saves notebook outputs; a normal Jupyter run is also supported. A Colab-host session is not part of the local verification.

Individual components:

```bash
python final_v6/reproduce_v5.py
python final_v6/retrieve_nci.py
python final_v6/build_reports.py
```

The last command assumes the result tables have already been generated. NCI retrieval uses the cached responses by default; call `retrieve(refresh=True)` in Python to download current responses. It raises errors on incomplete or unexpected replies. The included cache preserves the reviewed results even if the live website changes.

## Code and audit records

- [brfss_v6.py](brfss_v6.py): v5 helper plus the accepted v4 covariance correction for post-period slopes.
- [analysis_v6.py](analysis_v6.py): NCI verification, complete sex-specific quit uncertainty, counts-only sample planning and final figures.
- [retrieve_nci.py](retrieve_nci.py): public NCI map-service queries for 99 counties and the published Iowa state estimates.
- [reproduce_v5.py](reproduce_v5.py): unchanged v5 statistical cells with path adapters.
- [build_reports.py](build_reports.py) and [report_layout.py](report_layout.py): documents generated directly from saved tables.
- [input_manifest.json](input_manifest.json): SHA-256 protection for all 246 files in input snapshot `a3620793e732ebbc1d41990f5fbdc9c83425de80`.
- [NCI provenance](reference/nci_provenance.json): exact query URLs, raw-response hashes and retrieval date. [Service origin](reference/nci_service_origin.json) records the connection to the NCI map scripts.
- [Validation](outputs/validation.json) and [v5 reproduction](outputs/tables/v5_reproduction.csv): machine-readable checks.

All work products are confined to `final_v6/`; intermediate reruns are in the ignored `work/` subfolder.

## Planning and interpretation limits

The primary sample target combines interval precision, effective n ≥50 and RSE ≤30%. Design effects are projected from marginal full-design effects and the cells' Kish weight factors, with a floor of one. Kish-only and fixed 1.5/2.0 scenarios are supplied. Power targets are secondary. Requirements are completed adult or valid current-smoker quit interviews per sex cell; adult sample projections assume unchanged cell shares, smoking rates, response yield and questionnaire mix. Long equivalent pooling windows signal a need for better sampling rather than a recommendation to combine decades.

NCI and the direct estimates share BRFSS input, and NCI also uses NHIS and model covariates. Their comparison is contextual, not independent gold-standard validation. Verified NCI sex-specific summaries sometimes fail arithmetic recombination; that observation alone does not identify a source-data error. The direct sex estimates are retained with uncertainty, while the discrepancy is disclosed.

County text classification and nonresponse remain limitations. Groups overlap, so their smoker shares cannot be added. Quit attempts exclude successful recent quitters and do not measure cessation success. The final report concentrates on outreach, access, burden and improved subgroup surveillance.
