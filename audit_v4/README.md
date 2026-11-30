# Independent review and corrected analysis of test_v3

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jsemprini/polk-brfss-test/blob/main/audit_v4/Polk_BRFSS_v4.ipynb)

Reviewed November 30, 2026. All additions are confined to `audit_v4/`; earlier files are preserved. The input snapshot is commit `de6e5b25719af4708e397f38784e0fb55850f192`. Only this GitHub repository supplies data, codebooks, questionnaires and prior results. No Zenodo dependency is used.

## Decision

Mostly agree with the v3 revisions. All 25 committed CSV tables reproduce within floating-point tolerance. Retain the recovered quit-attempt fields, split-form weights, permissive county rule and primary numerical estimates. The corrected interpretation requires these qualifications:

- A fitted statewide 2021 interruption is supported, but a flat trend is not established. The pre-2021 slope is −0.47 percentage points/year (95% CI −0.85 to −0.10). The post-2021 slope is +0.77 (95% CI −0.58 to +2.11; p=0.266). V3 omitted uncertainty for the latter coefficient sum; the slope-change test addresses a different hypothesis.
- The 97% partial-interview finding reproduces. It does not identify every stopping point or establish the response assumptions needed to eliminate nonresponse bias. Response-cell calibration changes Polk negligibly, while explicit half/double missing-outcome odds scenarios give 44.8%/48.5%.
- County validation supports the permissive primary rule, conditional on the state reported-or-imputed county-raking reference. It does not independently verify true residential county.
- The 2023 version weighting is retained, with a full-frame alternative and a qualification about the 34 QSTVER 20 smokers, all of whom have partial interviews. The v3 Colab badge and helper selection are corrected.

Recent (2021–2025) Polk smoking is **12.7%** (95% CI 11.6–14.0), and quit attempts among current smokers are **46.6%** (40.5–52.8). These are distinct outcomes. Smoking fell from 19.5% in 2011–2013 to 11.9% in 2023–2025. The recent Black–White smoking gap remains significant; its widening is not confirmed. Education-gap narrowing is exploratory after adjustment for multiple gap-change tests.

## Deliverables

| File | Contents |
| --- | --- |
| [Corrected findings PDF](reports/Polk_BRFSS_v4_Findings.pdf) · [Word](reports/Polk_BRFSS_v4_Findings.docx) · [Markdown](reports/Polk_BRFSS_v4_Findings.md) | Findings, figures, annual weighted/raw tables and technical appendix, 9 pages |
| [Independent audit PDF](reports/Polk_BRFSS_v4_Audit.pdf) · [Word](reports/Polk_BRFSS_v4_Audit.docx) · [Markdown](reports/Polk_BRFSS_v4_Audit.md) | Agreements, remaining issues, evidence and corrections, 5 pages |
| [One-page brief PDF](reports/Polk_BRFSS_v4_One_Page_Brief.pdf) · [Word](reports/Polk_BRFSS_v4_One_Page_Brief.docx) · [Markdown](reports/Polk_BRFSS_v4_One_Page_Brief.md) | Highlights and practical implications |
| [Polk_BRFSS_v4.ipynb](Polk_BRFSS_v4.ipynb) | Executed Python notebook, 34 code cells |
| [brfss_v4.py](brfss_v4.py) | V3 estimator with the post-slope covariance contrast corrected |
| [diagnostics.py](diagnostics.py) · [survey_core.py](survey_core.py) | Required independent validation, nonresponse and eligibility sensitivity analysis |
| [reproduce_v3.py](reproduce_v3.py) | Original v3 numerical reproduction with only input/output path adaptation |
| [build_reports.py](build_reports.py) · [report_layout.py](report_layout.py) | Report generation directly from saved tables |
| [Tables](outputs/tables) · [Figures](outputs/figures) | CSV results and PNG/SVG figures |
| [Input hashes](input_manifest.json) · [Validation](outputs/v4_validation.json) · [Final checks](outputs/final_checks.json) | Provenance and audit evidence |

## Reproduce

Open the Colab badge and run all cells. The setup clones this repository and verifies the 149 original input files against their recorded SHA-256 hashes. If an input file has subsequently changed, the notebook stops and names it. For the original audit snapshot, use a checkout retaining the recorded input bytes and this `audit_v4/` directory.

For local execution from the repository root:

```bash
python -m pip install -r audit_v4/requirements.txt
python audit_v4/reproduce_v3.py
python audit_v4/execute_notebook.py
```

The first script recreates v3 tables in the ignored `audit_v4/work/` directory and compares them with `test_v3/tables.zip`. The second executes every notebook cell using in-process IPython, saves its outputs, performs required checks and builds reports. A normal Jupyter run is also supported. The recorded run used local IPython, not an actual Google Colab host; a Colab-host session was not tested.

To regenerate only documents after table creation:

```bash
python audit_v4/build_reports.py
```

Dependencies are pinned in [requirements.txt](requirements.txt). A fresh Python environment avoids conflicts with unrelated installed packages.

## Verification and limits

- All 25 original v3 tables reproduced at `rtol=1e-10`, `atol=1e-12`.
- Six independent `samplics` mean/SE comparisons passed, including split-form years. Lone-PSU strata are excluded identically from both implementations for this package comparison only; primary results retain documented grand-mean centering.
- Fifteen annual quit mean/SE comparisons against a separate score implementation and three numerical response-calibration derivative checks passed.
- All 34 notebook code cells executed locally without errors. The inventory-label cell was subsequently rerun with identical harmonized data; mathematical results were unchanged.
- The 9-page findings report, 5-page audit and one-page brief were rendered and visually reviewed in both PDF and Word layouts.

Weights do not remedy unverified text county assignment or all nonresponse. The state county-raking reference can include imputation. The 2021 questionnaire transition is confounded with calendar time. Missing-outcome scenarios and bounds are assumption analyses, not confidence intervals. These repeated cross sections do not identify intervention effects or the success rate of quit attempts. Published benchmarks already included in the source package were reproduced, not independently re-sourced outside GitHub.
