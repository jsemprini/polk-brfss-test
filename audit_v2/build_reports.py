"""Build all narrative deliverables directly from the audited result tables.

DOCX and PDF use identical content blocks. PDF generation requires no office software,
so the reports can also be regenerated in Colab. Source data are never downloaded here.
"""
from pathlib import Path
from html import escape
import json
import numpy as np
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE=Path(__file__).resolve().parent
T=BASE/'outputs/tables';F=BASE/'outputs/figures';R=BASE/'reports';R.mkdir(exist_ok=True)
def read(n):return pd.read_csv(T/(n+'.csv'))
annual=read('annual_estimates');period=read('period_estimates');sub=read('polk_subgroups')
gaps=read('disparity_gap_changes');trends=read('trend_tests');ends=read('endpoint_changes')
geo=read('geography_contrasts');sens=read('sensitivity_estimates');bounds=read('quit_nonresponse_bounds')
inv=read('source_inventory');rep=read('original_replication_comparison');profile=read('polk_smoker_profile')
pop=read('study_population');meta=json.loads((BASE/'outputs/run_metadata.json').read_text())
counts=read('geography_sample_sizes').groupby('geo').n.sum().to_dict()
GROUPS=['Polk County','Nearby counties','Selected other metro counties','Iowa overall']
SHORT={'Polk County':'Polk','Nearby counties':'Nearby','Selected other metro counties':'Other metros','Iowa overall':'Iowa'}
def pct(x,d=1):return f'{100*x:.{d}f}' if pd.notna(x) else 'Unavailable'
def ci(r,scale=100):return f'{scale*r.est:.1f} ({scale*r.lo:.1f} to {scale*r.hi:.1f})'+('*' if bool(getattr(r,'flag',False)) else '')
def num(x):return f'{x:.3f}'
def getp(y,g='Polk County',p='2021-2025',adj=False):
    return period[(period.outcome==y)&period.geo.eq(g)&period.period.eq(p)&period.adjusted.eq(adj)].iloc[0]
def gets(by,lev,y='current_smoker',p='2021-2025',adj=False):
    return sub[(sub.outcome==y)&sub.period.eq(p)&sub.variable.eq(by)&sub.level.eq(lev)&sub.adjusted.eq(adj)].iloc[0]
def getgap(by,a,y='current_smoker'):
    return gaps[(gaps.outcome==y)&gaps.variable.eq(by)&gaps.group.eq(a)].iloc[0]
def getend(y,g='Polk County'):return ends[(ends.outcome==y)&ends.geo.eq(g)].iloc[0]
def gettrend(y,comparison='Polk County',kind='slope'):
    return trends[(trends.outcome==y)&trends.comparison.eq(comparison)&trends.kind.eq(kind)].iloc[0]
def par(s):return ('p',s)
def h(s):return ('h',s)
def table(headers,rows,widths=None):return ('table',(headers,rows,widths))
def fig(n,height=2.55):return ('image',(str(F/n),height))
def note(s):return ('note',s)
def page(title,*blocks):return (title,list(blocks))

sm=getend('current_smoker');qa=getend('quit_attempt');fr=getend('former_among_ever')
low=gets('income','<$25k');high=gets('income','$75k+');black=gets('race_eth','Black, non-Hispanic');white=gets('race_eth','White, non-Hispanic')
edu=getgap('education','Less than high school');bg=getgap('race_eth','Black, non-Hispanic')
polkqa=getp('quit_attempt');iowaqa=getp('quit_attempt','Iowa overall')
delta=geo[(geo.outcome=='current_smoker')&geo.period.eq('2021-2025')&geo.comparison.eq('Nearby counties')].iloc[0]

def annual_rows(outcome,unweighted=False):
    out=[]
    for y in range(2011,2026):
        row=[str(y)]
        for g in GROUPS:
            r=annual[(annual.outcome==outcome)&annual.geo.eq(g)&annual.year.eq(y)].iloc[0]
            row.append(pct(r.unweighted) if unweighted else ci(r))
        out.append(row)
    return out

def pooled_rows(outcome):
    return [[SHORT[g],*[ci(getp(outcome,g,p)) for p in ['2011-2015','2016-2020','2021-2025']]] for g in GROUPS]

full=[]
full.append(page('Smoking and quit attempts in Polk County Iowa',
    par('Corrected findings from Iowa BRFSS 2011 to 2025 | November 30 2026'),
    par(f'Adult cigarette smoking declined substantially in Polk County. Weighted prevalence fell from {pct(sm.early)}% in 2011-2013 to {pct(sm.recent)}% in 2023-2025, a change of {pct(sm["diff"])} percentage points (95% CI {pct(sm.lo)} to {pct(sm.hi)}). The data also show persistent socioeconomic and racial differences within Polk.'),
    par('The prior analysis reproduced computationally, but its conclusion that quit-attempt data ended in 2020 was incorrect. State-added questions allow a complete 2011-2025 series. Correct questionnaire-version weights are essential in 2022 and 2024. These are repeated annual cross sections; they do not follow individuals over time.'),
    h('Recent geographic comparisons'),
    table(['Area','Current smoking %','Quit attempts %','Former smoker share %'],
          [[SHORT[g],ci(getp('current_smoker',g)),ci(getp('quit_attempt',g)),ci(getp('former_among_ever',g))] for g in GROUPS],[.9,1.7,1.7,1.7]),
    note('Pooled 2021-2025. Cells show weighted percent and 95% CI. Smoking denominator: adults with known smoking status. Quit-attempt denominator: current smokers with valid responses in the eligible questionnaire sample. Former-smoker share denominator: ever smokers.'),
    h('What the findings support'),
    par(f'Polk smoking was {pct(delta["diff"])} points higher than the nearby comparison set in 2021-2025 (95% CI {pct(delta.lo)} to {pct(delta.hi)}). There was no clear evidence that its decline differed from known other Iowa counties or selected other metros. This is not evidence of equivalence.'),
    par(f'Polk quit attempts were estimated at {pct(polkqa.est)}% in 2021-2025 (95% CI {pct(polkqa.lo)} to {pct(polkqa.hi)}). Lower recent point estimates warrant attention, but the Polk endpoint change remains imprecise. Black-White and income differences in smoking identify populations for further local assessment; these data do not identify why those differences arose.'),
    note('Source: https://github.com/jsemprini/polk-brfss-test at input snapshot 9221552b25ce50c35b1688181a89643bb7953d43. All results use the conservative county crosswalk described in the appendix. Detailed tables and reproducible code accompany this report.')))

st=gettrend('current_smoker');dv=gettrend('current_smoker','Known other Iowa counties','Polk slope minus comparator')
full.append(page('Current cigarette smoking trends',
    fig('current_smoker_trends.png',2.55),
    table(['Year','Polk','Nearby','Other metros','Iowa'],annual_rows('current_smoker'),[.45,1.45,1.45,1.45,1.45]),
    note('Weighted percentages with 95% logit intervals. Other metros means the seven selected comparison counties. Raw sample percentages appear later; denominators, effective sample sizes and event counts are in annual_estimates.csv.'),
    par(f'The survey-weighted linear trend in Polk was {st.estimate_pp:.2f} percentage points per year (95% CI {st.lo:.2f} to {st.hi:.2f}). Its slope differed from known other Iowa counties by {dv.estimate_pp:.2f} points per year (95% CI {dv.lo:.2f} to {dv.hi:.2f}; p={dv.p:.3f}). A single linear slope summarizes the series and does not require every year to decline.'),
    par(f'In 2021-2025, Polk prevalence was {pct(getp("current_smoker").est)}% crude and {pct(getp("current_smoker",adj=True).est)}% age-standardized; Iowa was {pct(getp("current_smoker","Iowa overall").est)}% and {pct(getp("current_smoker","Iowa overall",adj=True).est)}%, respectively. Age standardization describes composition differences and does not remove all confounding.')))

qtrend=gettrend('quit_attempt');iqtrend=gettrend('quit_attempt','Iowa overall')
full.append(page('Past year cigarette quit attempts',
    fig('quit_attempt_trends.png',2.55),
    table(['Year','Polk','Nearby','Other metros','Iowa'],annual_rows('quit_attempt'),[.45,1.45,1.45,1.45,1.45]),
    note('Percent of current cigarette smokers. Asterisk: n or Kish effective n below 50, or RSE above 30%, or a boundary estimate. These are analyst screening rules, not an official publication standard. Split forms reduce the annual sample in 2022 and 2024.'),
    par(f'Polk quit attempts were {pct(qa.early)}% in 2011-2013 and {pct(qa.recent)}% in 2023-2025, a change of {pct(qa["diff"])} points (95% CI {pct(qa.lo)} to {pct(qa.hi)}; p={qa.p:.3f}). The full-series Polk slope was {qtrend.estimate_pp:.2f} points per year (95% CI {qtrend.lo:.2f} to {qtrend.hi:.2f}). Iowa overall showed a declining descriptive trend of {iqtrend.estimate_pp:.2f} points per year.'),
    par('Quit attempts among people who still smoke omit successful recent quitters. These estimates cannot establish motivation, treatment uptake, relapse, or the success rate of attempts. Missing quit responses increased after 2020, which limits interpretation of the extended trend.')))

dispairs=[('race_eth','Black, non-Hispanic'),('race_eth','White, non-Hispanic'),('income','<$25k'),('income','$75k+'),('education','Less than high school'),('education','College graduate'),('freq_mental_distress','14+ days'),('freq_mental_distress','0-13 days')]
full.append(page('Smoking disparities within Polk County',
    fig('polk_disparities.png',2.6),
    table(['Group','2011-2015 %','2021-2025 %','Recent n'],
          [[('Poor mental health '+lev if by=='freq_mental_distress' else lev),ci(gets(by,lev,p='2011-2015')),ci(gets(by,lev)),str(int(gets(by,lev).n))] for by,lev in dispairs],[2.2,1.45,1.45,.65]),
    par(f'Recent smoking prevalence was {pct(low.est)}% below $25,000 household income and {pct(high.est)}% at $75,000 or more, a ratio of {low.est/high.est:.2f}. Income categories are nominal dollars and do not measure the same real purchasing power throughout the study.'),
    par(f'Black non-Hispanic adults had prevalence of {pct(black.est)}%, compared with {pct(white.est)}% among White non-Hispanic adults. The recent gap was {pct(bg.gap_recent)} points (95% CI {pct(bg.recent_lo)} to {pct(bg.recent_hi)}). The Black-specific change estimate is very imprecise; a point estimate near its early level does not establish that no decline occurred.'),
    note('NH means non-Hispanic. Groups overlap across demographic dimensions. Age-standardized subgroup results are provided in polk_subgroups.csv, with uncertainty. Disparity estimates are descriptive and are not adjusted causal effects.')))

gaprows=[]
for r in gaps[gaps.outcome.eq('current_smoker')].itertuples():
    names={'race_eth':('Black vs White NH' if r.group.startswith('Black') else 'Hispanic vs White NH'),'income':'<$25k vs $75k+',
           'education':'<HS vs college','freq_mental_distress':'14+ vs 0-13 poor mental health days','sex':'Men vs women','age_group':'45-54 vs 18-24'}
    gaprows.append([names[r.variable],pct(r.gap_recent),f'{pct(r.change)} ({pct(r.lo)} to {pct(r.hi)})',f'{r.p:.3f}',f'{r.q_within_outcome:.3f}'])
full.append(page('Changes in disparities and former smoker share',
    h('Smoking gaps and their changes'),
    table(['Comparison','Recent gap pp','Change in gap pp and 95% CI','p','BH q'],gaprows,[2.1,.75,1.75,.55,.55]),
    note('Change compares the 2021-2025 gap with the 2011-2015 gap. Confidence intervals and p values are unadjusted. BH q addresses seven exploratory smoking gap-change tests. Full results include all outcomes and a 21-test family sensitivity.'),
    par(f'The education gap narrowed by {pct(-edu.change)} points in the point estimates (unadjusted p={edu.p:.3f}), but its BH q was {edu.q_within_outcome:.3f}. This is exploratory evidence of narrowing. The age contrast remained detectable after multiplicity adjustment. The Black-White gap change had p={bg.p:.3f}; this does not demonstrate that the gap is stable or will widen in the future.'),
    h('Former smokers among ever smokers'),
    table(['Area','2011-2015 %','2016-2020 %','2021-2025 %'],pooled_rows('former_among_ever'),[1.05,1.65,1.65,1.65]),
    par(f'Using three-year endpoints, the former-smoker share in Polk rose from {pct(fr.early)}% to {pct(fr.recent)}% (change {pct(fr["diff"])} points; 95% CI {pct(fr.lo)} to {pct(fr.hi)}). This is a stock measured among surviving resident ever smokers, not a flow of successful quit attempts. Age, initiation, mortality, migration, cohort replacement and cessation can all change it.'),
    par('Lower former-smoker shares among some demographic groups warrant investigation. They do not establish lower cessation success, equivalent opportunities to quit, or a specific failure of treatment. The subgroup quit-attempt estimates cannot resolve those mechanisms.')))

qmap=[]
for y,field,weight,pdfpg in [(2011,'STOPSMK2','_LLCPWT','2011-2020 core'),(2021,'SATQ21','_LLCPWT','2021 p 16'),
    (2022,'SACUQ2','_LCPWTV1','2022 p 21 Form A'),(2023,'SACUQ2','_LLCPWT','2023 p 12 both forms'),
    (2024,'SACUQ2','_LCPWTV2','2024 p 23 Form B'),(2025,'SATQ1','_LLCPWT','2025 p 19')]:
    qmap.append(['2011-2020' if y==2011 else str(y),field,weight,pdfpg])
full.append(page('Technical appendix harmonization and geography',
    par(f'The analysis includes {meta["n"]:,} Iowa respondents across 15 survey years. All records have _STATE=19, positive final weights, nonmissing strata and PSUs, and unique annual respondent identifiers. Current smoking agrees with the independent _RFSMOK3 risk indicator in all {meta["independent_checks"]["smoking_indicator_agreement_n"]:,} jointly valid records.'),
    h('Quit attempt crosswalk'),
    table(['Years','Data field','Applicable weight','Questionnaire evidence'],qmap,[.7,1.0,1.2,2.5]),
    note('Page numbers refer to PDF pages in questions/. The 2022 and 2024 version-specific codebooks corroborate the form-weight design. In those years, every observed quit response belongs to the stated weighted version. Missing values in STOPSMK2 do not mean the question was absent from the survey.'),
    h('Other harmonized variables'),
    par('Current smoking: _SMOKER3 codes 1 or 2 versus 3 or 4; code 9 is missing. Former-smoker share: code 3 versus 1 or 2 among ever smokers. Age: _AGE_G six adult groups. Education: _EDUCAG four categories. Race and ethnicity: _RACEGR2, _RACEGR3 or _RACEGR4 by availability, with Hispanic origin represented separately and other or multiracial non-Hispanic groups combined. Sex: _SEX, SEX1 or SEX by availability; this is the released binary survey variable, not a comprehensive measure of gender. Income: INCOME2 through 2020 and INCOME3 thereafter; high-income categories are collapsed to $75,000 or more. Frequent mental distress: MENTHLTH 14-30 days versus 1-13 days or code 88 for none.'),
    h('County reconstruction and comparison sets'),
    par(f'The conservative crosswalk assigns {meta["county_assigned_pct"]:.1f}% of respondents and identifies {meta["n_polk"]:,} Polk respondents. Exact names and explicit aliases require a unique region-consistent candidate. Other text requires a county-name similarity of at least 0.85 and a 0.10 lead over the next county name. These analyst-selected cutoffs reduce arbitrary assignments; they do not establish higher measured accuracy without restricted county codes.'),
    par('Nearby counties are Boone, Dallas, Jasper, Madison, Marion, Story and Warren. Selected other metros are Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott and Woodbury. Alternative six-county and four-metro lists from the request are sensitivity analyses. County-unknown respondents remain in Iowa overall; primary disjoint geographic tests use only known other counties.'),
    note('The state region field changes from six categories to seven in 2025. The crosswalk is learned within year. Region agreement is a coarse consistency check, not independent county-level validation.')))

sg=read('singleton_sensitivity');maxsd=float(100*(sg.se_centered-sg.se_certainty).abs().max())
full.append(page('Technical appendix survey estimation and verification',
    h('Weighted ratios and domain variance'),
    par('For a domain D with observed binary outcome y, p = sum(w D y) / sum(w D). A respondent outside the domain or with missing outcome contributes zero to the linearized score z = w D (y - p) / sum(w D). These zero-score records stay in the full eligible design. Scores are summed within PSU and centered within stratum. The with-replacement variance is the sum across strata of m/(m-1) times squared centered PSU totals. This is a design-based ratio estimator, not an unweighted mean or an effective-sample-size binomial variance.'),
    par('For quit attempts in 2022 and 2024, the design first selects the full sample with positive _LCPWTV1 or _LCPWTV2, respectively. It then estimates current smokers as a domain. Respondents in unasked forms are not treated as ordinary missing responses and are not weighted with _LLCPWT. Other outcomes use the full annual final weight. No finite population correction is used.'),
    h('Pooling intervals and age standardization'),
    par('Strata and PSUs are nested in survey year. Pooled weights are divided by the number of years; ratios are therefore population-weighted period averages, not equal-year arithmetic means. Proportion intervals use a logit transformation and a t critical value based on full-design PSUs minus strata. Nonoverlapping period changes use independent-sample variances and normal intervals. Direct age standardization uses the retained six-group 2000 US adult standard weights: 0.128810, 0.182648, 0.219077, 0.181650, 0.117541 and 0.170274. Age-specific covariance is retained.'),
    h('Singletons trends and exploratory testing'),
    par(f'Five full-sample strata contain a lone PSU across 2021, 2022 and 2024. The main estimator centers lone-PSU scores at the grand mean rather than assuming certainty. The certainty convention is a sensitivity; the largest annual SE difference across the reported comparisons is {maxsd:.4f} percentage points. This issue does not explain the major findings.'),
    par('Trends use weighted linear probability regression on survey year with a stratified sandwich covariance. Geographic divergence uses a year-by-group interaction on disjoint domains. The known-other-county comparator excludes unknown county records. An additional comparator including all respondents not assigned to Polk is supplied. These are descriptive regressions. Benjamini-Hochberg adjustment addresses exploratory disparity gap tests; nominal confidence intervals are not simultaneous intervals.'),
    h('Verification'),
    par('All 17 original CSV tables reproduced within numerical tolerance. Five corrected point-estimate and standard-error comparisons match samplics, including both split-form years. For that package comparison alone, singleton strata are removed in both implementations. Main outputs retain them with centering. Additional checks verify source hashes, geography and coding constraints, invariance to multiplying all weights by a constant, and equality of person-level and annual-aggregate weighted regression slopes.'),
    note('The recorded environment and all check results are in requirements.txt, run_metadata.json, independent_validation.csv and original_replication_comparison.csv.')))

sr=[]
for label in ['Conservative primary','Original crosswalk','Exact names only','Original request lists','County raking proxy']:
    z=sens[(sens.analysis==label)&sens.period.eq('2021-2025')&sens.geo.eq('Polk County')]
    sr.append([label,*[ci(z[z.outcome==y].iloc[0]) for y in ['current_smoker','quit_attempt']]])
br=[]
for lab in ['2011-2015','2021-2025']:
    for g in ['Polk County','Iowa overall']:
        z=bounds[bounds.period.eq(lab)&bounds.geo.eq(g)].iloc[0]
        br.append([lab,SHORT[g],pct(z.weighted_missing_fraction),f'{pct(z.lower)} to {pct(z.upper)}'])
full.append(page('Technical appendix sensitivities and missing data',
    table(['Polk county assignment rule','Smoking % and 95% CI','Quit attempts % and 95% CI'],sr,[2.2,1.8,1.8]),
    note('Pooled 2021-2025. The county-raking proxy is an empirically inferred Polk category in _LLCPM13, available from 2013. It is a corroborating sensitivity, not a documented restricted county identifier. Alternative county lists change comparators rather than Polk membership.'),
    par('Polk smoking estimates are similar across the examined county rules. The conservative analysis also preserves the original report\'s broad pattern of recent disparities. The table above compares overall county estimates and does not validate each subgroup assignment. County matching affects coverage as well as precision, and the results do not prove that missing county assignments are random.'),
    h('Quit attempt nonresponse bounds'),
    table(['Period','Area','Weighted missing %','Worst case prevalence range %'],br,[1.0,.65,1.15,2.3]),
    note('Bounds assign every missing quit response among eligible current smokers to no or to yes. They are not confidence intervals and do not account for sampling uncertainty. The period is population weighted using the applicable annual or version weight.'),
    par('Among unweighted eligible current smokers, valid quit responses cover roughly 99-100% before 2021 and 90-93% thereafter. Later questionnaire placement, breakoff and other missingness may contribute, but the repository does not establish a mechanism. Complete-case estimates assume the remaining respondents adequately represent the target domain after weighting. The bounds make the dependence on unobserved responses explicit.'),
    par('Smoking status is missing for 0.4-5.2% of respondents by year; income nonresponse is retained as a separate category. The conservative county rule leaves 7.7% unassigned overall, with a higher share in some later years. Missingness rates and weighted county-unknown shares are tabulated separately. No outcome or county imputation is used.'),
    par('The supplied weights are raking-derived throughout this series, but geographic categories and calibration margins change. County-related margins appear in the codebooks and do not justify describing the weights as exclusively state-calibrated. The repository does not provide an external benchmark validating every reconstructed county total. These remain direct survey domain estimates, not official small-area model estimates.')))

full.append(page('Study population and raw sample estimates',
    par('The following percentages describe the pooled 2011-2025 study population using the released weights and conservative county assignments. Denominators exclude unknown values for the characteristic, except income, whose nonresponse category is retained.'),
    table(['Characteristic','Polk','Nearby','Other metros','Iowa'],
      [['Respondents unweighted n',*[f'{int(meta["n"] if g=="Iowa overall" else counts[g]):,}' for g in GROUPS]]]+
      [[label,*[pct((lambda z:(z.est*z.wsum).sum()/z.wsum.sum())(pop[pop.geo.eq(g)&pop.variable.eq(by)&pop.level.eq(lev)])) for g in GROUPS]]
       for label,by,lev in [('Age 18-24','age_group','18-24'),('Age 65+','age_group','65+'),('Female','sex','Female'),
       ('White non-Hispanic','race_eth','White, non-Hispanic'),('Black non-Hispanic','race_eth','Black, non-Hispanic'),
       ('Hispanic','race_eth','Hispanic'),('Income <$25k','income','<$25k'),('Income $75k+','income','$75k+'),
       ('Income not reported','income','Not reported'),('Less than high school','education','Less than high school'),
       ('College graduate','education','College graduate')]], [2.2,.85,.85,.85,.85]),
    h('Annual unweighted smoking percentages'),
    table(['Year','Polk','Nearby','Other metros','Iowa'],annual_rows('current_smoker',True),[.5,1.15,1.15,1.15,1.15]),
    note('These are raw respondent percentages, not population prevalence. The weighted counterparts and 95% CIs are on the smoking trends page. Exact denominator n, events, weighted denominator and effective n are in annual_estimates.csv. Geography counts for each year are in geography_sample_sizes.csv.')))

full.append(page('Raw quit attempt estimates and local priorities',
    table(['Year','Polk','Nearby','Other metros','Iowa'],annual_rows('quit_attempt',True),[.5,1.15,1.15,1.15,1.15]),
    note('Raw percentages of current smokers with valid responses; 2022 and 2024 use only the eligible questionnaire version. Population estimates require the corresponding weights.'),
    h('Opportunities supported by these descriptive data'),
    par('Prioritize local assessment of tobacco support access among adults with lower incomes, less education, and frequent mental distress. These populations have higher smoking prevalence and make up substantial portions of Polk smokers. Outreach partnerships with safety-net clinics, community organizations and behavioral-health services are plausible channels to evaluate; these data do not estimate their effects.'),
    par('Work with Black community partners to assess barriers, preferences and treatment access. The recent Black-White smoking gap remains after coarse age standardization, but its cause is not identified. Statewide menthol estimates provide context only: the Black estimate is based on 60 respondents and a Kish effective n of about 23, so it cannot characterize Polk specifically.'),
    par('Continue measuring cigarette quit attempts through the existing state-added questions. Preserve consistent wording, record questionnaire version, use the appropriate version weight and monitor response completion. Increasing usable annual samples would improve local precision. Do not recommend restoring a question that these files show was already being asked.'),
    h('Limits and future policy evaluation'),
    par('Self-report, survey nonresponse, uncertain county assignments, sparse subgroup samples, nominal income shifts and changing survey calibration limit inference. Cigarette smoking does not capture e-cigarettes or all nicotine use. Neither a lower former-smoker share nor a nonsignificant quit-attempt contrast identifies a cessation mechanism.'),
    par('A future difference-in-differences analysis needs a defined intervention date or continuous exposure, credible untreated counterfactuals, pre-treatment periods, no anticipatory effects and an exposure-specific identification argument. Similar full-series slopes are not a parallel-trends test. Continuous treatment requires methods suited to its dose and timing; binary adoption estimators are not automatically sufficient. With one treated county, conventional many-cluster inference is unsuitable without further justification. Spatial analysis should propagate direct-estimate uncertainty and avoid treating noisy county rates as error-free outcomes.')))

audit=[]
audit.append(page('Audit of the Polk County BRFSS smoking analysis',
    par('Computational reproduction and methodological review | November 30 2026'),
    par('Verdict: the prior numerical outputs reproduce, but the report requires major corrections. The strongest finding, a substantial decline in Polk cigarette smoking, remains. The main defect is the omitted 2021-2025 quit-attempt data. Several conclusions also confuse absence of statistical evidence with equality or interpret cross-sectional prevalence as cessation success.'),
    table(['Original result table','Rows','Reproduced'],[[r.table.replace('.csv',''),str(r.rows),'Yes'] for r in rep.itertuples()],[4.8,.5,.7]),
    note(f'All 17 tables match at rtol 1e-10 and atol 1e-12. Largest observed numerical difference: {rep.max_numeric_diff.max():.2g}. No original data, code or report was overwritten. Only the original notebook filesystem setup was adapted for the reproduction.'),
    par('This distinction matters: exact reproduction verifies that the committed outputs follow from the code. It cannot verify that the code selected all relevant variables, that county assignments are correct, or that the report interprets the estimates appropriately.')))

audit.append(page('Critical omission of state added quit attempt data',
    par('Finding A1  High materiality  Confirmed and corrected'),
    par('The original helper restricts QUIT_ATTEMPT_YEARS to 2011-2020 and explicitly sets quit_attempt to missing after 2020. Its input column list omits SATQ21, SACUQ2 and the relevant meaning of SATQ1 in 2025. The original report then states that Iowa stopped fielding quit attempts. That conclusion is contradicted by the questionnaires and populated state-added variables.'),
    table(['Years','Correct field','Correct weight','Evidence'],qmap,[.7,1.,1.2,2.5]),
    table(['Year','Usable Iowa responses','Eligible-smoker response %'],[[str(int(r.year)),str(int(r.quit_valid)),f'{100*r.quit_response_fraction:.1f}'] for r in inv[inv.year>=2021].itertuples()],[.7,1.9,2.2]),
    par('Finding A2  High materiality for the corrected analysis  Version weights required'),
    par('The 2022 cigarette-use item is on Form A; the 2024 tobacco item is on Form B. The observed responses fall entirely within _LCPWTV1 and _LCPWTV2 eligibility, respectively. Using _LLCPWT for a split-form item does not apply the released form-specific calibration. The corrected design retains all records in the eligible form before estimating smokers as a domain. In 2023 the item spans both forms and uses _LLCPWT.'),
    par(f'Corrected Polk quit attempts are {pct(polkqa.est)}% in 2021-2025 (95% CI {pct(polkqa.lo)} to {pct(polkqa.hi)}). The statewide 2011-2013 to 2023-2025 decline is {pct(-getend("quit_attempt","Iowa overall")["diff"])} points. A recommendation to restore the question is therefore inappropriate; improve continuity, version documentation, response completion and sample precision instead.'),
    note('Evidence paths and exact PDF page numbers are in questionnaire_evidence.csv. Variable availability and valid counts are in source_inventory.csv. Quit_weight_sensitivity.csv quantifies the effect of the weight choice on the same eligible sample.')))

audit.append(page('County assignment inference and reproducibility issues',
    h('A3 County accuracy is overstated'),
    par('The original crosswalk returns the first region-consistent fuzzy or alias candidate, even if several candidates share the region. For example, aliases for cities spanning Polk and Dallas can match both counties within the same region. A low fuzzy threshold applied to both counties and city aliases also permits weak matches. The reported 99.74% region agreement is reproducible, but it is not a county accuracy rate: regions contain multiple counties and the county-region mapping was learned from the same exact-name sample.'),
    par(f'Correction: leave ambiguous candidates unassigned, use unique higher-threshold county-name matches, preserve an auditable crosswalk, and compare alternative rules. Coverage falls from 95.5% to {meta["county_assigned_pct"]:.1f}%; Polk membership changes from 14,569 to {meta["n_polk"]:,}. Higher precision is intended but cannot be measured without a reference county identifier. The main Polk smoking conclusion changes little.'),
    h('A4 Lone PSU strata silently contribute no variance'),
    par(f'The original _var_from_scores function drops strata with one PSU. There are five such full-sample strata, without evidence that these are certainty units. The corrected estimator centers lone-PSU scores and shows certainty handling as a sensitivity. The largest observed annual SE difference is {maxsd:.4f} percentage points; this flaw has little numerical impact here but should not be silent.'),
    h('A5 Public notebook paths are broken'),
    par('The committed notebook and README point to analysis/, but the files are under test_v1/. A fresh Colab clone tries to change into a directory that does not exist. The audit supplies a new notebook with root detection, an existing audit_v2 path, explicit dependencies, source hash checks and executable result validation. The original table reproduction used a path adapter and therefore does not certify that the old Colab link works as written.'),
    h('A6 Weight and geography descriptions need correction'),
    par('The final weights are raking-derived, but the codebooks include county-related margins with changing categories. The region coding also changes in 2025. It is too strong to describe the design as having no relevant changes inside the series or to describe every weight as exclusively state-calibrated. The selected metro county list is an analyst-defined comparator, not an exhaustive Iowa metro classification. These qualifications do not invalidate use of the supplied annual weights.'),
    note('Original crosswalk logic: test_v1/brfss_polk.py, assign_county and _candidates. Original variance logic: _var_from_scores. Original paths: notebook setup and README Colab link. Corrected sensitivity tables preserve the consequences of each change.')))

audit.append(page('Interpretation and inferential issues',
    h('A7 Former smoker share does not measure cessation success'),
    par('Statements that fewer Black smokers succeed or that staying quit is the clearest mechanism are not identified by these data. Former/ever smoking is a prevalence stock among surviving residents. It mixes initiation, age and cohort, cessation, mortality and migration. Quit attempts are conditioned on currently smoking and exclude successful recent quitters. Cross-sectional attempt and former-smoker rates cannot estimate a probability of success.'),
    h('A8 Nonsignificance does not establish equality or no change'),
    par('The report says the Polk pace was no different, that attempts did not change, and that there was no quitting gap. The tests fail to detect some differences; they do not establish equivalence. Likewise, a nearly unchanged Black smoking point estimate with wide intervals cannot establish that the decline skipped Black adults. Corrected text reports estimates, intervals and the limits of precision.'),
    h('A9 Exploratory multiplicity changes the education claim'),
    par(f'The original education gap-change result is marginally significant without adjustment. With conservative county matching it has p={edu.p:.3f}, but BH q={edu.q_within_outcome:.3f} among seven smoking gap-change tests. The corrected report describes possible narrowing, not a confirmed improvement. Recent income, education and Black-White smoking differences remain detectable in this exploratory test family. Changes in relative ratios were not separately tested and should not be described as statistically demonstrated.'),
    h('A10 Full series trends cannot validate a future causal design'),
    par('The original future-work section says parallel pre-trends were found, although it analyzes the full series without a defined intervention or pre-treatment window. A nonsignificant group-by-year interaction is neither a parallel-trends diagnostic for a specified exposure nor proof of the identifying assumption. Binary adoption methods also do not automatically identify a continuous-dose effect. Future work needs a separate exposure-specific design and inference suitable for the number of treated counties.'),
    h('A11 Precision and targeting claims need restraint'),
    par('Race-specific quit estimates are sparse, and a large raw n can hide a small effective n. The new tables add events, Kish effective n, intervals and explicit flags. The statewide Black menthol estimate is based on n=60 and effective n about 23; it is contextual, not a Polk estimate. Direct weighted smoker counts depend on uncertain county membership and should not be treated as validated county population totals. Interventions are proposed for assessment, not claimed effective from these data.'),
    h('A12 Missingness and nominal income limit comparisons'),
    par('Quit response completion is substantially lower after 2020, and county nonassignment varies over time. Complete-case estimates may change with selection. The corrected report adds missingness tables and worst-case quit-response bounds. Nominal income brackets and broad combined race categories also limit temporal and subgroup interpretation. These limitations remain after the computational corrections.')))

audit.append(page('Confirmed findings and impact of correction',
    table(['Finding','Audit conclusion'],[
        ['15 annual files and 124819 Iowa respondents','Confirmed; source hashes retained and annual IDs checked'],
        ['Current smoking recode from _SMOKER3','Confirmed against _RFSMOK3 in all jointly valid records'],
        ['Taylor domain means and standard errors','Original formulas reproduce and match independent package checks'],
        ['Full design retained for subgroup estimates','Confirmed for the original helper and retained in corrected analysis'],
        ['Within year county region lookup','Confirmed; correctly allows the region recoding in 2025'],
        ['Smoking decline in Polk','Confirmed under multiple county assignment rules'],
        ['Recent socioeconomic and racial smoking gaps','Broad descriptive pattern confirmed with uncertainty'],
        ['Quit attempts unavailable after 2020','Incorrect; all five later years recovered'],
        ['Significant narrowing of education gap','Does not pass the specified multiplicity adjustment'],
        ['Quitting success or policy mechanisms identified','Unsupported; corrected interpretation is descriptive']],[2.25,3.7]),
    h('Numerical impact on the recent Polk estimates'),
    table(['County crosswalk','Smoking 2021-2025 %','Quit attempts 2021-2025 %'],
          [[label,pct(sens[(sens.analysis==label)&sens.geo.eq('Polk County')&sens.period.eq('2021-2025')&sens.outcome.eq('current_smoker')].iloc[0].est),
            pct(sens[(sens.analysis==label)&sens.geo.eq('Polk County')&sens.period.eq('2021-2025')&sens.outcome.eq('quit_attempt')].iloc[0].est)]
           for label in ['Original crosswalk','Conservative primary','Exact names only','County raking proxy']],[2.2,1.8,1.8]),
    note('The original crosswalk row uses newly recovered quit responses with the correct weights; the original published analysis supplied no 2021-2025 quit estimate. Small changes in smoking follow from more conservative county membership.'),
    h('What remains unresolved'),
    par('The repository does not supply a gold-standard restricted county code, a nonresponse validation study, externally validated county population totals, or an intervention exposure suitable for causal identification. The corrected analysis cannot resolve these gaps. It provides transparent direct estimates and sensitivity analyses rather than certifying every county assignment or proposing causal conclusions.'),
    h('Audit trail and deliverables'),
    par('The new workflow is additive under audit_v2/. It includes a Colab notebook, analysis and report helpers, original-table reproduction, a pinned source manifest, recorded dependency versions, all result tables, figures in PNG/SVG/PDF, this audit, a corrected findings report and a one-page brief. The original test_v1 files are preserved. All data, questionnaires, codebooks and baseline results were obtained from the GitHub repository.'),
    note('Repository: https://github.com/jsemprini/polk-brfss-test. Input snapshot: 9221552b25ce50c35b1688181a89643bb7953d43. Audit checks and original numerical comparisons are machine-readable. The audit is a review of this snapshot, not certification of the underlying survey response process.')))

brief=[page('Polk County smoking and quit attempts',
    par('Iowa BRFSS highlights | Corrected analysis | November 30 2026'),
    par(f'Cigarette smoking declined substantially in Polk County, but important disparities remain. Weighted smoking prevalence fell from {pct(sm.early)}% in 2011-2013 to {pct(sm.recent)}% in 2023-2025, a decline of {pct(-sm["diff"])} percentage points (95% CI {pct(-sm.hi)} to {pct(-sm.lo)}).'),
    table(['2021-2025 pooled measure','Polk','Nearby','Other metros','Iowa'],
          [['Current smoking %',*[pct(getp('current_smoker',g).est) for g in GROUPS]],
           ['Quit attempts among current smokers %',*[pct(getp('quit_attempt',g).est) for g in GROUPS]]],[2.8,.7,.7,.8,.6]),
    h('What stands out'),
    par(f'Polk smoking was {pct(delta["diff"])} points higher than the nearby comparison set (95% CI {pct(delta.lo)} to {pct(delta.hi)}). Its overall decline did not clearly differ from selected other metros or known other Iowa counties.'),
    par(f'Income and education gaps are large. In 2021-2025, smoking was {pct(low.est)}% below $25,000 household income versus {pct(high.est)}% at $75,000 or more. Adults without a high school diploma had prevalence of {pct(gets("education","Less than high school").est)}%, compared with {pct(gets("education","College graduate").est)}% among college graduates.'),
    par(f'Black non-Hispanic adults had smoking prevalence of {pct(black.est)}% versus {pct(white.est)}% among White non-Hispanic adults. The gap was {pct(bg.gap_recent)} points (95% CI {pct(bg.recent_lo)} to {pct(bg.recent_hi)}). Evidence that this gap widened is inconclusive.'),
    par(f'Quit-attempt data exist through 2025. The earlier report missed state-added fields. Polk quit attempts averaged {pct(polkqa.est)}% in 2021-2025 (95% CI {pct(polkqa.lo)} to {pct(polkqa.hi)}). The Polk endpoint decline is imprecise, and recent quit-response nonresponse is higher. Former-smoker share does not measure the success rate of quit attempts.'),
    h('Local priorities'),
    par('Assess access to tobacco support with lower-income communities, Black community partners and behavioral-health services. Use the existing state-added quit questions consistently, with correct version weights and larger usable local samples. These data identify populations for attention; they do not identify the causes of disparities or the effects of an intervention.'),
    note('Survey weighted repeated cross sections, not individual follow-up. Counties are reconstructed from text; uncertain matches are excluded from county groups and retained statewide. Nearby and other metro groups are selected comparison sets. All 17 original tables reproduced; corrected methods, uncertainty, county lists and sources are in the full report and audit. Source: github.com/jsemprini/polk-brfss-test, snapshot 9221552.'))]

def write_docx(pages,path,brief=False):
    d=Document();s=d.sections[0]
    s.page_width=Inches(8.5);s.page_height=Inches(11)
    s.top_margin=Inches(.62);s.bottom_margin=Inches(.62);s.left_margin=Inches(.65);s.right_margin=Inches(.65)
    styles=d.styles
    for name in ['Normal','Body Text']:
        styles[name].font.name='Arial';styles[name].font.size=Pt(10 if not brief else 10.3)
        styles[name].paragraph_format.space_after=Pt(6)
        styles[name].paragraph_format.line_spacing=1.04
    styles['Title'].font.name='Arial';styles['Title'].font.size=Pt(20 if brief else 21)
    styles['Title'].font.color.rgb=RGBColor(0,0,0)
    styles['Title'].paragraph_format.space_after=Pt(8)
    styles['Heading 1'].font.name='Arial';styles['Heading 1'].font.size=Pt(15)
    styles['Heading 1'].font.color.rgb=RGBColor(0,0,0)
    styles['Heading 1'].paragraph_format.space_after=Pt(7)
    styles['Heading 2'].font.name='Arial';styles['Heading 2'].font.size=Pt(11.5)
    styles['Heading 2'].font.color.rgb=RGBColor.from_string('176B95')
    styles['Heading 2'].paragraph_format.space_before=Pt(6);styles['Heading 2'].paragraph_format.space_after=Pt(5)
    for i,(title,blocks) in enumerate(pages):
        if i:d.add_page_break()
        d.add_paragraph(title,'Title' if i==0 else 'Heading 1')
        for kind,v in blocks:
            if kind in ['p','note']:
                pp=d.add_paragraph(v)
                if kind=='note':
                    for rr in pp.runs:rr.font.size=Pt(8);rr.font.color.rgb=RGBColor.from_string('4D5961')
                    pp.paragraph_format.space_after=Pt(5)
            elif kind=='h':d.add_paragraph(v,'Heading 2')
            elif kind=='image':
                pathim,height=v
                from PIL import Image as PILImage
                im=PILImage.open(pathim);ratio=im.width/im.height
                d.add_picture(pathim,height=Inches(height),width=Inches(height*ratio))
                d.paragraphs[-1].paragraph_format.space_after=Pt(3)
            elif kind=='table':
                heads,rows,widths=v;t=d.add_table(rows=1,cols=len(heads));t.autofit=False
                widths=widths or [1]*len(heads);widths=[w/sum(widths)*7.2 for w in widths]
                for j,x in enumerate(heads):t.rows[0].cells[j].text=str(x)
                header=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');header.append(repeat)
                for row in rows:
                    cells=t.add_row().cells
                    for j,x in enumerate(row):cells[j].text=str(x)
                for ri,row in enumerate(t.rows):
                    pr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');pr.append(cant)
                    for j,c in enumerate(row.cells):
                        c.width=Inches(widths[j]);tcPr=c._tc.get_or_add_tcPr()
                        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9F1F5' if ri==0 else ('F5F7F8' if ri%2==0 else 'FFFFFF'));tcPr.append(shade)
                        for pp in c.paragraphs:
                            pp.paragraph_format.space_after=Pt(2);pp.paragraph_format.space_before=Pt(2);pp.paragraph_format.line_spacing=1.0
                            for rr in pp.runs:rr.font.size=Pt(8.4 if len(heads)>=5 else 8.8);rr.bold=(ri==0)
                # Make grid and cell widths agree; prevents Word/LibreOffice from retaining equal columns.
                for j,w in enumerate(widths):t.columns[j].width=Inches(w)
                d.add_paragraph().paragraph_format.space_after=Pt(1)
    footer=s.footer.paragraphs[0];footer.alignment=2
    rr=footer.add_run('Polk County BRFSS  |  ');rr.font.name='Arial';rr.font.size=Pt(8)
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
    d.core_properties.title=pages[0][0];d.core_properties.author='';d.core_properties.subject='Iowa BRFSS descriptive survey analysis'
    # Remove inherited Word template paragraph rules, including the default Title rule.
    for element in [d.styles.element,d.element]:
        for border in element.xpath('.//w:pBdr'):border.getparent().remove(border)
    d.save(path)

def write_pdf(pages,path,brief=False):
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if Path(font).exists():
        pdfmetrics.registerFont(TTFont('Audit',font));pdfmetrics.registerFont(TTFont('AuditBold',bold));face,bface='Audit','AuditBold'
    else:face,bface='Helvetica','Helvetica-Bold'
    sty={'body':ParagraphStyle('body',fontName=face,fontSize=9.1 if not brief else 9.6,leading=12.8,spaceAfter=6),
         'note':ParagraphStyle('note',fontName=face,fontSize=7.1,leading=9.5,textColor=colors.HexColor('#4D5961'),spaceAfter=5),
         'title':ParagraphStyle('title',fontName=bface,fontSize=19,leading=23,spaceAfter=9),
         'h1':ParagraphStyle('h1',fontName=bface,fontSize=14,leading=18,spaceAfter=8),
         'h2':ParagraphStyle('h2',fontName=bface,fontSize=10.8,leading=14,spaceAfter=5,spaceBefore=5,textColor=colors.HexColor('#176B95')),
         'cell':ParagraphStyle('cell',fontName=face,fontSize=7.3,leading=9.4),
         'head':ParagraphStyle('head',fontName=bface,fontSize=7.3,leading=9.4)}
    story=[]
    for i,(title,blocks) in enumerate(pages):
        if i:story.append(PageBreak())
        story.append(Paragraph(escape(title),sty['title' if i==0 else 'h1']))
        for kind,v in blocks:
            if kind in ['p','note','h']:story.append(Paragraph(escape(v),sty[{'p':'body','note':'note','h':'h2'}[kind]]))
            elif kind=='image':
                from PIL import Image as PI
                p,hgt=v;im=PI.open(p);story.append(Image(p,height=hgt*72,width=hgt*72*im.width/im.height));story.append(Spacer(1,4))
            elif kind=='table':
                heads,rows,widths=v;weights=widths or [1]*len(heads)
                widths=[w/sum(weights)*7.2*72 for w in weights]
                data=[[Paragraph(escape(str(x)),sty['head']) for x in heads]]+[[Paragraph(escape(str(x)),sty['cell']) for x in row] for row in rows]
                tt=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
                tt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9F1F5')),
                                        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F7F8')]),
                                        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),
                                        ('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
                story.extend([tt,Spacer(1,6)])
    def footer(canv,doc):
        canv.setFont(face,7);canv.setFillColor(colors.HexColor('#59666E'))
        canv.drawRightString(7.85*72,.34*72,f'Polk County BRFSS  |  {doc.page}')
    doc=SimpleDocTemplate(str(path),pagesize=(8.5*72,11*72),leftMargin=.65*72,rightMargin=.65*72,
                           topMargin=.62*72,bottomMargin=.62*72,title=pages[0][0],author='')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def write_md(pages,path):
    text=[]
    for i,(title,blocks) in enumerate(pages):
        text+=['# '+title,'']
        for kind,v in blocks:
            if kind in ['p','note']:text+=[v,'']
            elif kind=='h':text+=['## '+v,'']
            elif kind=='image':text+=['![Figure](../outputs/figures/'+Path(v[0]).name+')','']
            elif kind=='table':
                heads,rows,_=v;text+=['| '+' | '.join(heads)+' |','| '+' | '.join(['---']*len(heads))+' |']
                text+=['| '+' | '.join(str(s).replace('|','/') for s in row)+' |' for row in rows];text+=['']
    path.write_text('\n'.join(text))

def main():
    for name,pages,brief_flag in [('Polk_BRFSS_Audit_Report',audit,False),('Polk_BRFSS_Corrected_Findings',full,False),('Polk_BRFSS_One_Page_Brief',brief,True)]:
        write_docx(pages,R/(name+'.docx'),brief_flag);write_pdf(pages,R/(name+'.pdf'),brief_flag);write_md(pages,R/(name+'.md'))
        print(name,'logical pages',len(pages))

if __name__=='__main__':main()
