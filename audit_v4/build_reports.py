"""Generate v4 findings, independent review and one-page highlights from saved results."""
from pathlib import Path
import json
import pandas as pd
from report_layout import write_docx,write_pdf,write_md

B=Path(__file__).resolve().parent;T=B/'outputs/tables';F=B/'outputs/figures';R=B/'reports';R.mkdir(exist_ok=True)
def read(n):return pd.read_csv(T/(n+'.csv'))
period=read('table5b_period_estimates');smk=read('table2_smoking_annual');quit=read('table3_quit_attempt_annual')
sub=read('table6_polk_smoking_by_subgroup');gaps=read('table9_polk_disparity_gaps')
trend=read('table5_trend_tests');seg=read('v4_segmented_components');adj=read('v4_observed_2020_2021_change')
scenarios=read('v4_nonresponse_scenarios');cal=read('v4_response_calibration');county=read('tableA3_polk_validation_summary')
repro=read('v3_reproduction');inventory=read('table0_quit_item_inventory');sens=read('table11_sensitivity')
validation=json.loads((B/'outputs/v4_validation.json').read_text());source=json.loads((B/'input_manifest.json').read_text())
G=['Polk County','Nearby counties','Other metro counties','Iowa overall']
SHORT={'Polk County':'Polk','Nearby counties':'Nearby','Other metro counties':'Selected other metros','Iowa overall':'Iowa'}
P='2021–2025'
def pr(y,g='Polk County',period_label=P):return period[(period.outcome==y)&period.geo.eq(g)&period.period.eq(period_label)].iloc[0]
def sr(by,level,p=P):return sub[sub.variable.eq(by)&sub.level.eq(level)&sub.period.eq(p)].iloc[0]
def sg(term,g='Iowa overall'):return seg[seg.geo.eq(g)&seg.term.eq(term)].iloc[0]
def gap(label):return gaps[gaps.outcome.eq('Current smoking')&gaps.comparison.eq(label)].iloc[0]
def pct(x):return f'{100*x:.1f}'
def ci_pct(r):return f'{r.est_pct:.1f} ({r.lo:.1f} to {r.hi:.1f})'
def ci_dec(r):return f'{pct(r.est)} ({pct(r.lo)} to {pct(r.hi)})'
def p(x):return f'{x:.3f}'
def para(s):return ('p',s)
def h(s):return ('h',s)
def note(s):return ('note',s)
def tab(head,rows,widths=None):return ('table',(head,rows,widths))
def fig(n,height=2.55):return ('image',(str(F/n),height))
def page(title,*blocks):return title,list(blocks)
def annual_rows(df,raw=False):
    rows=[]
    for yr in range(2011,2026):
        row=[str(yr)]
        for g in G:
            r=df[df.year.eq(yr)&df.geo.eq(g)].iloc[0]
            row.append(pct(r.unweighted) if raw else ci_dec(r)+('*' if r.flag else ''))
        rows.append(row)
    return rows

polk=pr('Quit attempt');state=pr('Quit attempt','Iowa overall');shift=sg('2021_level_shift');post=sg('post_slope');pre=sg('pre_slope')
black=sr('race_eth','Black, non-Hispanic');white=sr('race_eth','White, non-Hispanic')
racial=gap('Black, non-Hispanic vs White, non-Hispanic');education=gap('Less than high school vs College graduate')
qcal=cal[cal.period.eq('2021-2025')&cal.geo.eq('Polk County')].iloc[0]
iscal=cal[cal.period.eq('2021-2025')&cal.geo.eq('Iowa overall')].iloc[0]
pscen=scenarios[scenarios.period.eq('2021-2025')&scenarios.geo.eq('Polk County')]
lo=pscen[pscen.assumption.eq('All missing no')].iloc[0].est
hi=pscen[pscen.assumption.eq('All missing yes')].iloc[0].est
half=pscen[pscen.assumption.eq('Missing odds half')].iloc[0].est
double=pscen[pscen.assumption.eq('Missing odds double')].iloc[0].est
sample=read('table1_study_population')
smk_tr=trend[trend.outcome.eq('Current smoking')&trend.geo.eq('Polk County')].iloc[0]

full=[]
full.append(page('Polk County smoking and quit attempts corrected findings',
    para('Iowa BRFSS 2011 to 2025 | Version 4 | November 30 2026'),
    para('The v3 revisions substantially improve the analysis. All 25 committed v3 result tables reproduce. The revised quit-attempt fields and 2022/2024 version weights are retained, as is the permissive county rule as the primary text-based definition. The central smoking and recent quit-attempt estimates remain unchanged.'),
    para(f'Polk cigarette smoking fell from {smk_tr.start_pct:.1f}% in 2011-2013 to {smk_tr.end_pct:.1f}% in 2023-2025. Current smoking and quit-attempt measures remain different outcomes: the latter is measured among people who still smoke and excludes successful recent quitters.'),
    tab(['2021-2025 area','Smoking % and 95% CI','Quit attempts % and 95% CI'],
        [[SHORT[g],ci_pct(pr('Current smoking',g)),ci_pct(pr('Quit attempt',g))] for g in G],[1.4,2.2,2.2]),
    h('How to read the extended quit attempt series'),
    para(f'Iowa shows a fitted 2021 level shift of {pct(shift.est)} percentage points (95% CI {pct(shift.lo)} to {pct(shift.hi)}), coinciding with the move to a state-added section. The cause cannot be separated from pandemic-era or other real changes. The post-2021 slope is {pct(post.est)} points per year (95% CI {pct(post.lo)} to {pct(post.hi)}); the data do not establish a flat trajectory.'),
    para(f'Polk quit attempts were {polk.est_pct:.1f}% in 2021-2025 (95% CI {polk.lo:.1f} to {polk.hi:.1f}). Response-cell reweighting changes that point estimate negligibly, but relies on assumptions about missing outcomes. Neither that sensitivity nor interview disposition codes rule out selection bias.'),
    note('Source: https://github.com/jsemprini/polk-brfss-test at snapshot '+source['source_commit']+'. All outputs are in audit_v4. This report uses repeated cross sections, not individual follow-up. Selected comparison counties are listed in the appendix.')))

modelrows=[]
for g in ['Iowa overall','Polk County']:
    for term,label in [('pre_slope','2011-2020 slope pp/year'),('2021_level_shift','2021 fitted level shift pp'),('post_slope','2021-2025 slope pp/year')]:
        z=sg(term,g);modelrows.append([SHORT[g],label,ci_dec(z),p(z.p)])
full.append(page('Quit attempt trends across the 2021 change',
    fig('fig7_segmented_quit.png',2.75),
    tab(['Area','Model component','Estimate and 95% CI','p'],modelrows,[.75,2.2,1.7,.55]),
    para(f'The pre-2021 statewide slope is {pct(pre.est)} points per year (95% CI {pct(pre.lo)} to {pct(pre.hi)}; p={p(pre.p)}). Thus the series is not demonstrably flat on both sides of the interruption. Polk slopes and its fitted step are substantially less precise.'),
    para('The step coefficient compares the post-period intercept with an extrapolation of the fitted pre-period line at 2021. It is not an estimate of the effect of moving the question, nor is it the raw adjacent-year change. The latter is calculated separately below.'),
    tab(['Observed 2020 to 2021','Change pp','95% CI','p'],[[SHORT[r.geo],pct(r.change),f'{pct(r.lo)} to {pct(r.hi)}',p(r.p)] for r in adj[adj.geo.isin(['Iowa overall','Polk County'])].itertuples()],[1.8,.8,1.8,.6]),
    note('Segmented model: y = intercept + year slope + post2021 level term + post2021 times years since 2021. Alternative 2020 and 2022 interruptions are supplied as diagnostics, not as a search for the smallest p value. All intervals are conditional on the stated descriptive survey regression.')))

full.append(page('Current smoking by geography and year',
    fig('fig1_smoking_trends.png',2.45),
    tab(['Year','Polk','Nearby','Selected metros','Iowa'],annual_rows(smk),[.45,1.45,1.45,1.45,1.45]),
    note('Weighted prevalence and nominal 95% logit intervals. Denominators, Kish effective sample sizes and flags are in table2_smoking_annual.csv. The raw percentages appear later.'),
    para(f'Polk smoking declined by {smk_tr.change_pp:.1f} points between the three-year endpoints (95% CI {smk_tr.change_lo:.1f} to {smk_tr.change_hi:.1f}). Its average linear change was {smk_tr.slope_pp_per_yr:.2f} points per year. Tests did not detect a difference from the known-other-county trend; this does not establish equal rates of decline.'),
    para('The results are broadly robust to the text county rule and the state county-raking classification. Age standardization changes Polk little and raises the statewide estimate because of differences in age composition. No tobacco policy effect is identified by these descriptive comparisons.')))

dispairs=[('race_eth','Black, non-Hispanic'),('race_eth','White, non-Hispanic'),('income','<$25k'),('income','$75k+'),
          ('education','Less than high school'),('education','College graduate'),('freq_mental_distress','14+ days'),('freq_mental_distress','0-13 days')]
dr=[]
for by,lev in dispairs:
    a=sr(by,lev,'2011–2015');b=sr(by,lev)
    dr.append([('Poor mental health '+lev if by=='freq_mental_distress' else lev),ci_dec(a),ci_dec(b),str(int(b.n))])
gr=[]
for row in gaps[gaps.outcome.eq('Current smoking')].itertuples():
    label=row.comparison.replace(', non-Hispanic',' NH').replace('Less than high school','<HS').replace('College graduate','college')
    gr.append([label,f'{row.gap2_pp:.1f}',f'{row.change_in_gap_pp:.1f} ({row.change_lo:.1f} to {row.change_hi:.1f})',p(row.change_q_BH)])
full.append(page('Smoking disparities within Polk County',
    tab(['Group','2011-2015 % and CI','2021-2025 % and CI','Recent n'],dr,[2.1,1.65,1.65,.6]),
    para(f'The recent Black-White non-Hispanic gap was {racial.gap2_pp:.1f} points (95% CI {racial.gap2_lo:.1f} to {racial.gap2_hi:.1f}). The estimated widening was {racial.change_in_gap_pp:.1f} points, with an interval spanning zero; it is not confirmed. High prevalence in lower-income and less-educated groups remains a descriptive priority for local assessment.'),
    tab(['Smoking contrast','Recent gap pp','Change in gap pp and 95% CI','BH q'],gr,[2.3,.7,1.8,.55]),
    note('Gap changes compare 2011-2015 with 2021-2025. BH q adjusts seven exploratory smoking gap-change tests; confidence intervals remain nominal. NH means non-Hispanic.'),
    para(f'The education-gap narrowing has unadjusted p={p(education.change_p)} and BH q={p(education.change_q_BH)}. It should be described as exploratory. Nominal income thresholds do not represent constant purchasing power across years. Sparse subgroup estimates and broad combined racial categories limit interpretation.')))

full.append(page('Past year quit attempts by geography and year',
    fig('fig2_quit_attempt_trends.png',2.45),
    tab(['Year','Polk','Nearby','Selected metros','Iowa'],annual_rows(quit),[.45,1.45,1.45,1.45,1.45]),
    note('Percent of current smokers with valid quit responses in the analysis frame. Asterisk denotes n or Kish effective n below 50, or RSE above 30%. These are analyst screening rules. Split-form samples are smaller in 2022 and 2024.'),
    para('Cross-2021 endpoint differences remain valid descriptions of the recorded series, but cannot distinguish a real behavioral change from altered measurement or response. Same-period geographic and demographic contrasts also require comparable response and measurement; they are not automatically unaffected by the questionnaire transition.'),
    para('The former-smoker share is provided separately in the result tables. It is a stock among surviving resident ever smokers, shaped by cessation, initiation, age and cohort, migration and mortality. It does not estimate the success rate of quit attempts.')))

nr=[]
for g in ['Polk County','Iowa overall']:
    c=cal[cal.period.eq('2021-2025')&cal.geo.eq(g)].iloc[0]
    nr.append([SHORT[g],pct(c.complete_case),pct(c.est),f'{100*(c.est-c.complete_case):.3f}',f'{100*c.se:.2f}'])
full.append(page('Nonresponse what the sensitivity analyses establish',
    para('Among the 369 missing post-2020 quit outcomes in the v3 version-defined frame, 358 occur in partial interviews, 8 are explicit do-not-know or refused responses, and 3 are blank outcomes in complete interviews. This strongly links missingness to interview completion. It does not reveal the unobserved outcomes or establish conditional independence of response.'),
    para('The statement that all partial nonrespondents stopped before the state-added section is too strong: three 2021 partial interviews with missing quit outcomes already contain the earlier state-added menthol response SATQ1. An exact last-question analysis would need more detailed interview paradata.'),
    tab(['Area','Observed %','Response-cell adjusted %','Change pp','Adjusted SE pp'],nr,[.8,1.,1.45,.9,1.15]),
    note('Response cells use year, age, sex and education. The new SE includes first-order estimation of cell expansion factors. One recent statewide target cell has no respondents and represents approximately 0.0011% of target weight; adjusted estimates cover supported cells. This loss is zero for Polk.'),
    tab(['Assumption for missing Polk outcomes','Resulting prevalence %'],
        [[r.assumption,pct(r.est)] for r in pscen.itertuples()],[3.6,1.4]),
    para(f'The corrected worst-case range is {pct(lo)}% to {pct(hi)}%. If missing respondents have half or twice the observed odds of a quit attempt, the resulting prevalence is {pct(half)}% or {pct(double)}%, respectively. These are explicit assumptions, not observed findings or confidence intervals. The near-zero calibration change cannot exclude these possibilities.'),
    para('For 2023, all 34 smokers coded to QSTVER 20 have partial interviews. The codebook labels this category a single cell-phone questionnaire, but the supplied files do not establish whether its coding is fully independent of breakoff. V3 combined-version weighting is retained; a full-sample-weight alternative includes these records in nonresponse accounting. The main conclusion is stable, while response-rate interpretation remains conditional.')))

mapping=[['2011-2020','STOPSMK2','_LLCPWT'],['2021','SATQ21','_LLCPWT'],['2022','SACUQ2','_LCPWTV1'],
         ['2023','SACUQ2','_LCPWTVk times n_k / (n_1+n_2)'],['2024','SACUQ2','_LCPWTV2'],['2025','SATQ1','_LLCPWT']]
cr=[[r.rule.split(' (')[0],f'{r.sensitivity_pct:.2f}',f'{r.ppv_pct:.2f}',str(int(r.false_pos)),str(int(r.reference_unassigned+r.reference_other_county))] for r in county.itertuples()]
characteristics=[]
for variable,level in [('Respondents (unweighted n)',''),('age_group','65+'),('sex','Female'),('race_eth','White, non-Hispanic'),
                       ('race_eth','Black, non-Hispanic'),('income','<$25k'),('income','$75k+'),('education','College graduate')]:
    v=sample[sample.variable.eq(variable)&sample.level.fillna('').eq(level)].iloc[0]
    characteristics.append([('Respondents n' if not level else level),*[v[g] for g in G]])
full.append(page('Technical appendix source variables geography and population',
    tab(['Years','Quit field','Analysis weight'],mapping,[1.,1.1,3.6]),
    note('Valid quit responses are 1=yes and 2=no among current smokers. For 2023, n_k is the full sample on version k, not the number of smokers or responders. Version-specific frames retain all eligible records before estimating smokers as a domain.'),
    tab(['Text rule','Sensitivity %','PPV %','Reference FP','Reference FN'],cr,[1.6,1.,1.,1.,1.]),
    para('These classification statistics are conditional on the state county-raking category for 2013-2025, which can incorporate imputed county. The category is inferred from strong county-name anchors, not from public labels identifying each numeric category as Polk. Retaining the permissive rule is reasonable because it recovers 88 reference-Polk cases at the cost of 9 extra reference errors among the 97 removals under the conservative rule.'),
    para('Nearby counties are Boone, Dallas, Jasper, Madison, Marion, Story and Warren. Selected other metros are Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott and Woodbury. These are analyst-defined sets. County-unknown records remain in statewide estimates and are excluded from the primary known-other-county comparison.'),
    tab(['Pooled 2011-2025 characteristic','Polk','Nearby','Selected metros','Iowa'],characteristics,[2.,.85,.85,1.,.85]),
    note('Population characteristic rows are weighted percentages except respondent counts. Detailed variable harmonization follows brfss_v4.py: _SMOKER3, six age groups, released binary sex, harmonized race/ethnicity, education, nominal income and poor mental-health days.')))

full.append(page('Technical appendix estimation uncertainty and reproducibility',
    h('Survey design and interval estimation'),
    para('Ratios use the final annual or version-specific weight, strata _STSTR and PSUs _PSU, with years nested in strata and PSU identifiers. Domains retain the full eligible design. For p=sum(w D y)/sum(w D), the linearized score is w D (y-p)/sum(w D); records outside the domain contribute zero. Stratified variance uses centered PSU totals and a with-replacement m/(m-1) correction. Lone-PSU strata are grand-mean centered, with certainty handling retained as a sensitivity.'),
    para('Pooled weights are divided by years pooled; proportions are population-weighted period ratios rather than equal-year averages. V3 normal critical values and logit prevalence intervals are retained. Nonoverlapping periods use independent-sample variances. Direct age standardization retains the six-group 2000 adult standard weights used in the earlier packages and age-specific covariance.'),
    h('Post period slope and response calibration'),
    para('In the segmented model the post-period slope is beta_year + beta_slope_change. Its variance is V_year,year + V_change,change + 2 V_year,change. The v3 helper left this row\'s SE, interval and p value missing; v4 supplies the full linear contrast. The coefficient on post2021 is a descriptive level interruption, not an identified causal effect.'),
    para('For response cell h, let W_h be target smoker weight, R_h respondent weight, f_h=W_h/R_h, and a identify a geographic domain. With adjusted p and denominator D=sum(w R a f), define r_h=sum_cell(w R a (y-p))/R_h. The calibration score is w [E r_h + R f_h {a(y-p)-r_h}]/D, where E denotes target smokers and R denotes respondents. This includes the estimated factor terms. A zero-response cell cannot be repaired by reweighting alone.'),
    h('Verification and scope'),
    para('All 25 v3 tables reproduce within floating-point tolerance. Six mandatory independent-package mean/SE checks pass. Fifteen annual quit-attempt mean/SE calculations also match a separate score implementation. Three numerical derivative checks verify the new calibration score. All source bytes are hashed; every output is written under audit_v4, and the new notebook selects its unique brfss_v4 helper explicitly.'),
    para('Self-report, unknown county residence, survey nonresponse, sparse subgroup cells, nominal income changes, and changing calibration and questionnaire versions remain limitations. The 2021 interruption cannot separate measurement from real behavior. Future causal or spatial work needs a specified exposure, credible comparison units, valid pre-treatment assumptions and inference suited to few treated counties. These data do not establish treatment effectiveness or cessation mechanisms.'),
    note('Reproduce with audit_v4/Polk_BRFSS_v4.ipynb. Source hashes: input_manifest.json. Environment: requirements.txt. Validation: v3_reproduction.csv, tableA4_samplics_validation.csv, v4_calibration_derivative_checks.csv and outputs/v4_validation.json.')))

full.append(page('Technical appendix raw sample percentages',
    h('Current smoking raw percentages'),
    tab(['Year','Polk','Nearby','Selected metros','Iowa'],annual_rows(smk,True),[.5,1.1,1.1,1.3,1.1]),
    h('Quit attempts raw percentages'),
    tab(['Year','Polk','Nearby','Selected metros','Iowa'],annual_rows(quit,True),[.5,1.1,1.1,1.3,1.1]),
    note('Raw sample percentages are not population estimates. Weighted counterparts, denominator n, effective n, response completion and survey uncertainty are supplied in the main tables.')))

audit=[]
audit.append(page('Independent review of the test v3 BRFSS revisions',
    para('Verdict mostly agree with corrections still required | November 30 2026'),
    para('The v3 revisions correctly preserve the recovered quit-attempt data and the split-form weights, add useful evidence on county classification, and improve interpretation of the 2021 interruption. All 25 committed result tables reproduce. I agree that my earlier conservative county choice lost reference-Polk respondents for little gain in predictive value. The permissive primary choice is defensible.'),
    tab(['Revision or claim','Review conclusion'],[
        ['2011-2025 quit crosswalk and 2022/2024 weights','Agree and retain'],
        ['2023 combined-version weights','Retain; qualify why QSTVER 20 is excluded'],
        ['Segmented trend around 2021','Agree; add missing post-slope uncertainty'],
        ['Flat on either side of 2021','Not supported; pre-period decline is detectable and post-period uncertainty is wide'],
        ['County validation and permissive rule','Agree conditionally on state reported-or-imputed classification'],
        ['97 percent of missing outcomes are partial interviews','Confirmed; does not establish exact stopping point or missing at random'],
        ['Tiny calibration change narrows worst-case uncertainty','Disagree; requires unverified response assumptions'],
        ['Folder-independent and working Colab badge','Badge is wrong; fallback does not pin the intended helper']],[2.8,3.2]),
    para('The revised primary numerical findings remain: recent Polk smoking 12.7%, quit attempts 46.6%, and persistent income, education and racial smoking disparities. The changes in audit_v4 address uncertainty, response assumptions, reproducibility and reporting. They do not overturn those estimates.'),
    note('Reviewed snapshot: '+source['source_commit']+'. Sources: test_v3 code, notebook, tables.zip and audit documents; raw data, codebooks and questionnaires in the same GitHub repository. All prior folders are preserved.')))

audit.append(page('Trend interpretation and missing covariance',
    h('Finding one add uncertainty for the post period slope'),
    para('In test_v3/brfss_polk.py, segmented_trend sets the post_slope coefficient to the sum of two coefficients but explicitly fills its SE, p and interval with missing values. The slope_change_p subsequently reported in Table 5q tests the change in slope, not whether the post-period slope is zero. These hypotheses are different.'),
    tab(['Iowa model component','Estimate pp','95% CI','p'],
        [[label,pct(sg(term).est),f'{pct(sg(term).lo)} to {pct(sg(term).hi)}',p(sg(term).p)] for term,label in [('pre_slope','Pre-2021 slope per year'),('2021_level_shift','2021 fitted interruption'),('post_slope','Post-2021 slope per year'),('slope_change','Difference between slopes')]],[2.1,.85,1.6,.6]),
    para(f'The corrected post-2021 slope has p={p(post.p)}, whereas the reported slope-change p is {p(sg("slope_change").p)}. Failure to reject either hypothesis does not establish a flat post-period trajectory. The pre-period slope is negative and detectable, so the summary that both periods are roughly flat is too strong.'),
    h('Finding two distinguish a fitted interruption from an annual change'),
    para(f'The fitted Iowa step is {pct(shift.est)} points with p={p(shift.p)}. The observed 2020-to-2021 difference is {pct(adj[adj.geo.eq("Iowa overall")].iloc[0]["change"])} points with p={p(adj[adj.geo.eq("Iowa overall")].iloc[0].p)}. They answer different questions. The interruption compares 2021 with an extrapolated pre-period line.'),
    para('I agree that a single full-series slope should not be presented as a steady within-regime behavioral decline. Nevertheless, the prior endpoint differences remain arithmetically valid descriptions of the recorded series. They should carry the questionnaire-comparability caveat rather than be declared invalid trends in every sense.'),
    para('The timing of the 2021 step does not identify its cause. V3 appropriately notes that measurement, pandemic-era effects and real behavioral changes cannot be separated. Its stronger statement that within-period comparisons are unaffected also needs qualification: group-specific response or measurement effects can change those contrasts.'),
    note('Correction: store the full coefficient covariance in svy_glm and calculate the post slope as a covariance-aware linear contrast. Outputs: table5q_quit_attempt_segmented_trend.csv, v4_segmented_components.csv and v4_observed_2020_2021_change.csv.')))

audit.append(page('County classification and 2023 questionnaire eligibility',
    h('Finding three the county comparison is useful but conditional'),
    tab(['Text rule','Sensitivity %','PPV %','Reference FP','Reference FN'],cr,[1.6,1.,1.,1.,1.]),
    para('The 88 of 97 removals that are reference-Polk and the 9 reference errors reproduce exactly. This supports keeping the permissive rule as primary for the text-based domain. It does not mean that it is superior under every accuracy definition: the conservative rule has slightly higher PPV, while the permissive rule has higher sensitivity.'),
    para('My earlier statement that accuracy cannot be measured was too broad. Conditional classification statistics can be calculated against the state raking field. V3\'s stronger language that these are verified true county residences also exceeds the evidence. The county code may be imputed, and the Polk raking category is identified empirically from the text anchors rather than from a public table labeling the numeric values.'),
    h('Finding four qualify the 2023 eligibility interpretation'),
    para('Combined version weights are a defensible primary analysis for records assigned to versions 1 and 2. The codebook labels QSTVER 20 as the cell-phone single questionnaire, and SACUQ2 is blank for that category. However, all 34 current smokers in it have partial interviews; 238 of its 247 total interviews are partial. The repository does not establish that this classification is an independent assignment rather than partly a consequence of interview completion.'),
    para('Therefore the change from 92.3% to 95.1% quit response completion is conditional on the chosen version frame. It should not be described as a demonstrated correction of all misclassified nonresponse. V4 retains v3 weighting, reports the observed disposition pattern and adds the full-sample-weight alternative with QSTVER 20 included in missingness accounting.'),
    para('The pooled Polk estimate changes little under that alternative. This stability is useful, but it does not reveal why the single-version category was recorded. Additional state administration or interview routing documentation would resolve that remaining uncertainty.'),
    note('Evidence: code/IA23CODE_LLCP.docx, QSTVER frequency table; test_v3/brfss_polk.py, quit_weights and polk_reference. Additional outputs: v4_county_tradeoff.csv, v4_2023_version_disposition.csv and v4_2023_eligibility_sensitivity.csv.')))

audit.append(page('Nonresponse evidence and limits of reweighting',
    h('Finding five the completion pattern is real but the inference is too strong'),
    para('The count of 358 partial interviews among 369 missing binary quit outcomes reproduces: 97.0%. The other 11 outcomes comprise eight explicit do-not-know or refused responses and three blanks in complete interviews. This is strong evidence that completion status matters. It is not a direct record of the exact last question reached.'),
    para('Three 2021 partial nonrespondents already answered the earlier state-added SATQ1 tobacco question. Thus not every missing quit outcome can be described as an interview ending before the entire state-added section. More importantly, knowing why a response is absent does not identify the unobserved answer or establish the missing-at-random assumption.'),
    tab(['Recent Polk quantity','Estimate'],[
        ['Observed-response prevalence',f'{polk.est_pct:.2f}%'],
        ['Cell-reweighted prevalence',f'{100*qcal.est:.2f}%'],
        ['Cell-reweighted minus observed',f'{100*(qcal.est-qcal.complete_case):.4f} pp'],
        ['If missing odds are half observed odds',f'{pct(half)}%'],
        ['If missing odds are double observed odds',f'{pct(double)}%'],
        ['Unrestricted missing-outcome range',f'{pct(lo)}% to {pct(hi)}%']],[3.4,1.8]),
    para('The very small calibration change is confirmed for Polk and Iowa. It establishes robustness to that specific response model. It does not narrow the unrestricted bounds, and plausible alternative missing-outcome assumptions move the result by more than 0.1 point. These scenario estimates are not asserted to be true and are not sampling confidence intervals.'),
    h('Finding six include estimated response factors in the variance'),
    para(f'V3 treats response-cell factors as fixed when calculating its sensitivity SE. The factor-inclusive linearized Polk SE is {100*qcal.se:.3f} points, compared with {100*qcal.fixed_factor_se:.3f} under fixed factors. This small numerical correction is retained for methodological completeness. Three numerical derivatives validate the new score, and a zero-response statewide cell is explicitly reported.'),
    note('Outputs: v4_missing_response_reasons.csv, v4_nonresponse_scenarios.csv, v4_response_calibration.csv and v4_calibration_derivative_checks.csv. An observed completion pattern does not supply the missing-outcome assumption required for a narrower identification region.')))

audit.append(page('Execution reporting and audit closure',
    h('Finding seven fix the published path rather than infer a helper'),
    para('The v3 badge and reproduction instructions point to audit_v3/polk_brfss_analysis_v3.ipynb, while the uploaded file is under test_v3. The audit_v3 target is absent. The fallback sorts helper candidates only by whether their parent is named audit_v3; with that folder absent, it does not prefer test_v3 over test_v1. In this checkout it happened to choose test_v3. That success is not a guarantee of the intended helper in a different checkout or kernel.'),
    para('V4 names audit_v4/brfss_v4.py explicitly, checks the imported path and fixes the Colab badge. It never writes into earlier source folders. The original independent-package checks are numerically sound, but v3 catches every validation exception and allows execution to continue. V4 makes those checks mandatory.'),
    h('Verified and delivered'),
    tab(['Check','Outcome'],[
        ['Committed v3 CSV tables','25 reproduced within numerical tolerance'],
        ['Independent package means and SEs','6 matched, including split-form years'],
        ['Independent annual quit score calculations','15 matched'],
        ['New response-calibration derivatives','3 passed'],
        ['Post-period slope uncertainty','Full covariance contrast supplied'],
        ['Source protection','Pinned file hashes checked; previous folders preserved'],
        ['Report scope','Findings, technical appendix, audit and one-page brief supplied']],[3.25,2.7]),
    para('The source test_v3 package contains the audit-of-audit narrative and results, rather than a separate corrected findings report and brief. V4 supplies those standalone deliverables. The two smoking benchmark comparisons in the package also reproduce, but this GitHub-only review does not claim fresh external verification of the cited publications.'),
    para('Overall decision: retain the v3 core estimates and most revisions. Correct post-period uncertainty, response assumptions, reference-classification wording and paths before treating the package as final. No additional causal conclusions are justified.'),
    note('All new files are under audit_v4. Earlier versions remain available for comparison. Input snapshot '+source['source_commit']+'.')))

brief=[page('Polk County smoking and quit attempts highlights',
    para('Iowa BRFSS 2011 to 2025 | Corrected version 4 | November 30 2026'),
    para(f'Polk cigarette smoking declined from {smk_tr.start_pct:.1f}% in 2011-2013 to {smk_tr.end_pct:.1f}% in 2023-2025. The recent quit-attempt estimates from v3 are retained, with clearer uncertainty and nonresponse qualifications.'),
    tab(['2021-2025 area','Smoking %','Quit attempts %'],[[SHORT[g],f'{pr("Current smoking",g).est_pct:.1f}',f'{pr("Quit attempt",g).est_pct:.1f}'] for g in G],[2.5,1.4,1.4]),
    h('What is supported'),
    para(f'Polk quit attempts were {polk.est_pct:.1f}% among current smokers (95% CI {polk.lo:.1f} to {polk.hi:.1f}). The statewide series has a fitted {abs(100*shift.est):.1f}-point downward interruption at 2021, when the question moved to a state-added section. This timing cannot distinguish a measurement effect from real change.'),
    para(f'The statewide post-2021 slope is {pct(post.est)} points per year (95% CI {pct(post.lo)} to {pct(post.hi)}). A flat trend is not established. Cross-2021 changes should be described with the questionnaire-comparability caveat.'),
    para(f'The recent Black-White smoking gap in Polk was {racial.gap2_pp:.1f} points (95% CI {racial.gap2_lo:.1f} to {racial.gap2_hi:.1f}); widening is not confirmed. Income and education differences remain large. Evidence of education-gap narrowing is exploratory after multiple-testing adjustment.'),
    h('What still needs caution'),
    para(f'Most missing quit outcomes occur in partial interviews. Reweighting changes Polk negligibly under one response model; it cannot rule out nonresponse bias. If missing respondents have half or twice the observed odds of trying to quit, prevalence would be {pct(half)}% or {pct(double)}%, respectively. These are assumption-based scenarios, not observed results.'),
    para('The state county-raking category supports the permissive text rule as a practical primary definition. That validation is conditional on reported or imputed county and does not verify every residence. Use the findings to assess support access with lower-income communities, Black community partners and behavioral-health services; no intervention effect is identified.'),
    note('All 25 v3 tables reproduced. Code, corrected uncertainty, sources, county lists and limitations are in audit_v4 at github.com/jsemprini/polk-brfss-test. Current smokers exclude successful recent quitters; former-smoker share does not measure quit-attempt success.'))]

def main():
    for name,pages,is_brief in [('Polk_BRFSS_v4_Findings',full,False),('Polk_BRFSS_v4_Audit',audit,False),('Polk_BRFSS_v4_One_Page_Brief',brief,True)]:
        write_docx(pages,R/(name+'.docx'),is_brief);write_pdf(pages,R/(name+'.pdf'),is_brief);write_md(pages,R/(name+'.md'))
        print(name,len(pages),'logical pages')

if __name__=='__main__':main()
