"""Build the final findings, separate NCI audit and one-page brief from saved results."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from report_layout import write_docx,write_pdf,write_md
B=Path(__file__).resolve().parent;T=B/'outputs/tables';F=B/'outputs/figures';R=B/'reports'
G=['Polk County','Nearby counties','Other metro counties','Iowa overall']
SHORT={'Polk County':'Polk','Nearby counties':'Nearby','Other metro counties':'Other metros','Iowa overall':'Iowa'}
P='2021–2025'
def read(n):return pd.read_csv(T/f'{n}.csv')
def p(s):return ('p',s)
def h(s):return ('h',s)
def note(s):return ('note',s)
def tab(head,rows,widths=None):return ('table',(head,rows,widths))
def fig(name,height=2.6):return ('image',(str(F/f'{name}.png'),height))
def page(title,*blocks):return title,list(blocks)
def ci(est,lo,hi):return f'{est:.1f} ({lo:.1f} to {hi:.1f})'
def count(x):return f'{int(np.ceil(x)):,}'
def short(s):return s.replace(', non-Hispanic',' NH').replace('Other/multiracial','Other/multiracial').replace('Less than high school','<High school').replace('High school graduate','High school').replace('College graduate','College')

def build():
    R.mkdir(exist_ok=True)
    period=read('table5b_period_estimates');sex=read('table13b_period_estimates_by_sex');st=read('table13c_trends_by_sex')
    smk=read('table13_smoking_annual_by_sex');tm=read('targeting_matrix_with_uncertainty');nci=read('nci_polk_iowa_all_periods')
    ns=read('sample_size_summary');nc=read('sample_size_cells');coh=read('nci_sex_coherence_all_periods');agreement=read('nci_agreement_summary')
    source=json.loads((B/'input_manifest.json').read_text())
    def pr(outcome,g='Polk County',per=P):return period[period.outcome.eq(outcome)&period.geo.eq(g)&period.period.eq(per)].iloc[0]
    def sx(outcome,s,g='Polk County',per=P):return sex[sex.outcome.eq(outcome)&sex.geo.eq(g)&sex.sex.eq(s)&sex.period.eq(per)].iloc[0]
    def tr(s,g='Polk County'):return st[st.outcome.eq('Current smoking')&st.geo.eq(g)&st.sex.eq(s)].iloc[0]
    def priority(var,level):return tm[tm.variable.eq(var)&tm.level.eq(level)].iloc[0]
    def plan(var,level,target,scenario='projected_design'):return ns[ns.variable.eq(var)&ns.level.eq(level)&ns.target.eq(target)&ns.scenario.eq(scenario)].iloc[0]
    def rate(r):return ci(r.est_pct,r.lo,r.hi)
    men=sx('Current smoking','Male');women=sx('Current smoking','Female');qm=sx('Quit attempt','Male');qf=sx('Quit attempt','Female')
    areas=[]
    for g in G:
        a,b=pr('Current smoking',g),pr('Quit attempt',g)
        areas.append([SHORT[g],rate(a),rate(b)])
    targets=[('Household income','<$25k'),('Household income','$25k-<50k'),('Education','Less than high school'),
        ('Education','High school graduate'),('Race/ethnicity','Black, non-Hispanic'),('Frequent mental distress','14+ days'),('Age','45-54'),('Age','55-64'),('Sex','Male')]
    targetrows=[]
    for v,l in targets:
        r=priority(v,l)
        targetrows.append([('Mental distress' if v=='Frequent mental distress' else short(l)),
            ci(r.prev_2021_25,r.smoking_lo,r.smoking_hi),f'{r.prev_2011_15:.1f} to {r.prev_2021_25:.1f}',
            ci(r.quit_2021_25,r.quit_lo,r.quit_hi)+('*' if r.quit_flag else ''),f'{r.share_of_polk_smokers_pct:.1f}'])
    dims=[('income',x) for x in ['<$25k','$25k-<50k','$50k-<75k','$75k+']]+[('education',x) for x in ['Less than high school','High school graduate','Some college','College graduate']]+[('race_eth',x) for x in ['White, non-Hispanic','Black, non-Hispanic','Hispanic','Other/multiracial, non-Hispanic']]
    def planning_rows(target):
        rows=[]
        for v,l in dims:
            r=plan(v,l,target)
            q=nc[nc.variable.eq(v)&nc.level.eq(l)&nc.target.eq(target)&nc.scenario.eq('projected_design')].set_index('sex')
            rows.append([short(l),f'{int(q.loc["Male","current_denominator_5yr"])} / {int(q.loc["Female","current_denominator_5yr"])}',
                f'{count(q.loc["Male","required_actual_n"])} / {count(q.loc["Female","required_actual_n"])}',
                'Yes' if r.met_both_sexes else 'No',f'{r.equivalent_years:.1f}',count(r.annual_polk_n_for_5yr)])
        return rows
    ncirows=[]
    for per in sorted(nci.period.unique()):
        row=[per]
        for fips in [19153,19000]:
            a=nci[nci.period.eq(per)&nci.fips.eq(fips)&nci.sex.eq('Both')].iloc[0]
            row.extend([ci(a.direct,a.direct_lo,a.direct_hi),ci(a.nci_pct,a.nci_lcl,a.nci_ucl)])
        ncirows.append(row)
    findings=[
    page('Smoking and quit attempts in Polk County',
        p('Final findings | Iowa BRFSS 2011–2025 | November 30, 2026'),
        p('Smoking has declined substantially in Polk County, but the remaining burden is concentrated. The clearest opportunities are among lower-income adults, adults with a high school education or less, Black adults, and adults reporting frequent mental distress. Adults aged 55–64 have shown little improvement. Men continue to have higher smoking prevalence than women, while recent quit-attempt rates are similar.'),
        tab(['2021–2025 area','Smoking % and 95% CI','Quit attempts % and 95% CI'],areas,[1,1.7,1.7]),
        h('What the added sex analysis shows'),
        p(f'Polk smoking was {rate(men)}% among men and {rate(women)}% among women in 2021–2025. Between the three-year endpoints 2011–2013 and 2023–2025, men declined from {tr("Male").start_pct:.1f}% to {tr("Male").end_pct:.1f}%; women declined from {tr("Female").start_pct:.1f}% to {tr("Female").end_pct:.1f}%. Both groups improved.'),
        p(f'Recent quit attempts among current smokers were {rate(qm)}% for men and {rate(qf)}% for women. The wide intervals support a broad cessation-access strategy rather than choosing one sex based on this small difference.'),
        h('What the published benchmark adds'),
        p('NCI estimates and direct BRFSS estimates both show lower smoking in more recent periods. For Polk in 2021–2023, the matched direct estimate is 13.6%, compared with NCI’s model estimate of 11.4%. This is a useful directional check, not an exact replication: NCI combines BRFSS, NHIS and model covariates.'),
        note('Smoking is cigarette smoking among adults. Quit attempts refer to current smokers who reported stopping for at least one day in the past year to try to quit; successful recent quitters are excluded from this denominator. Estimates describe repeated cross sections, not individual follow-up.')),
    page('Smoking trends by sex and comparison area',
        fig('sex_smoking_trends',2.35),
        tab(['Area / sex','2011–2013 %','2023–2025 %','Change pp (95% CI)','Slope pp/year'],
            [[SHORT[g]+' / '+s,f'{tr(s,g).start_pct:.1f}',f'{tr(s,g).end_pct:.1f}',ci(tr(s,g).change_pp,tr(s,g).change_lo,tr(s,g).change_hi),f'{tr(s,g).slope_pp_per_yr:.2f}'] for g in G for s in ['Male','Female']], [1.1,.8,.8,1.6,.9]),
        p('Polk men have higher smoking prevalence and account for 56.2% of the weighted smokers in the text-assigned Polk domain. Women account for 43.8%, so lower prevalence does not imply a small need for services. The five-year relative declines are similar: about one third in each sex between 2011–2015 and 2021–2025.'),
        note('Solid lines show Polk; dashed lines show the comparison area. Bands are nominal 95% CIs for both series. Slopes summarize 2011–2025 on the percentage-point scale. Similar slopes do not establish identical trends. Nearby and other metro sets are defined in the appendix.')),
    page('Quit-attempt trends by sex',
        fig('sex_quit_periods',2.05),
        tab(['Area / sex','2011–2015 %','2016–2020 %','2021–2025 %','Recent smoker n'],
            [[SHORT[g]+' / '+s,*[f'{sx("Quit attempt",s,g,per).est_pct:.1f}' for per in ['2011–2015','2016–2020',P]],str(int(sx('Quit attempt',s,g).n))] for g in G for s in ['Male','Female']], [1.2,1,1,1,1]),
        p('In Polk, recent quit-attempt rates are similar for men and women. Neither estimate is precise enough to establish an important sex difference in cessation effort. The five-year estimates use 227 male and 195 female current smokers with valid responses, much fewer observations than the smoking estimates.'),
        p('The quit question moved from the core questionnaire to a later state-added section in 2021. The statewide fitted series shifts downward around that change. Comparisons crossing 2021 should be read with this caveat; the report uses recent levels to identify potential service gaps rather than treating the step as an established behavioral change.'),
        note('Full CIs and flags are in table13b_period_estimates_by_sex.csv. Annual sex-specific quit estimates are supplied in quit_annual_by_sex.csv but often have limited precision. Segmented slopes with complete uncertainty are in sex_quit_segmented_full_uncertainty.csv.')),
    page('Groups to prioritize for intervention outreach',
        tab(['Group','Smoking % (95% CI)','Early to recent %','Quit attempts % (95% CI)','Share of smokers %'],targetrows,[1.35,1.35,1,1.45,.8]),
        p('Income below $25,000 combines the highest smoking prevalence with relatively low quit attempts and a slow relative decline. Adults with less than high school education have high prevalence despite substantial improvement. High school graduates represent a particularly large share of remaining smokers, making them important for reach as well as prevalence.'),
        p('Black adults have high smoking prevalence and little net improvement between the five-year periods. Their quit-attempt estimate is based on only 40 respondents and should not be used to conclude that cessation support is sufficient. Adults reporting frequent mental distress combine high smoking prevalence with a lower quit-attempt point estimate. Adults aged 45–54 have relatively low quit attempts (40.3%); those aged 55–64 show a small decline and substantial current burden.'),
        note('Early = 2011–2015; recent = 2021–2025. Mental distress means 14+ poor mental-health days in the past 30 days. Asterisk: the quit estimate meets an analyst imprecision flag (n or Kish effective n below 50, or RSE above 30%). All rows are separate marginal groups. They overlap and their shares cannot be added. Weighted smoker shares describe the reconstructed text domain, not official county counts.')),
    page('Combine burden, improvement, quit attempts and reach',
        fig('intervention_priority_groups',3.0),
        h('Use these findings to choose engagement priorities'),
        p('Work with lower-income communities and organizations serving adults with limited formal education to assess affordability, practical access and continuity of cessation support. Include behavioral-health settings because frequent mental distress is associated with both high smoking prevalence and lower quit attempts. Engage Black community partners to understand persistent burden without attributing the pattern to individual motivation.'),
        p('Keep high school graduates and men in the broad outreach population because they account for large shares of smokers. Give adults aged 55–64 attention in service planning because their improvement has been slow. Maintain access for women and groups with lower prevalence; many smokers remain outside the highest-rate categories.'),
        h('Interpret low quit attempts as a signal to investigate'),
        p('A lower quit-attempt rate can reflect access barriers, dependence, prior experiences, readiness or survey response. These data do not distinguish those mechanisms or measure the effectiveness of services. Groups with high quit-attempt rates may still need sustained support, especially because the outcome counts attempts rather than successful cessation.'),
        note('Dashed lines mark Polk overall. Priorities use descriptive evidence and local reach, not a statistical-significance eligibility rule. The editable threshold matrix is a screening aid, not a validated ranking of need.')),
    page('Published NCI estimates as a cross-check',
        fig('nci_period_benchmark',2.3),
        tab(['Matched period','Polk direct % (CI)','Polk NCI % (CI)','Iowa direct % (CI)','Iowa NCI % (CI)'],ncirows,[.9,1.3,1.3,1.3,1.3]),
        p('The both-sexes series point in the same broad direction. Polk’s direct estimates exceed NCI in the three later periods, while the 2011–2013 direct estimate is lower. Statewide differences range from −0.8 to +1.3 points. All four Polk and all four Iowa pairs have overlapping 95% intervals.'),
        p('Agreement is reassuring but does not establish that either method is error-free. NCI uses NHIS and covariates in addition to BRFSS, with model smoothing and different treatment of geography. The estimates share BRFSS input; confidence-interval overlap is a descriptive check, not a formal independent test.'),
        note('NCI has no matching 2023–2025 estimate. The 11.9% direct endpoint for that period must not be compared as if it represented NCI’s 2021–2023 window. Official NCI state estimates are used here, not an average weighted by text-assigned BRFSS county respondents. Detailed findings are in the separate NCI benchmark audit.')),
    page('Sample needed for smoking by sex within demographic groups',
        p('The planning goal is a 95% interval with approximately ±5 percentage-point half-width in each sex cell, plus the analysis’s minimum effective n and RSE screen. Only counts and marginal planning rates are used; no sex-by-income, sex-by-education or sex-by-race smoking prevalence is estimated.'),
        tab(['Group','Have M / F over 5 yr','Need M / F over 5 yr','Both meet?','Equivalent years','Polk adults/year'],planning_rows('smoking_precision_5pp'),[1.45,1.1,1.1,.65,.8,1]),
        p('A five-year pool appears adequate for smoking precision by sex in several larger categories. It is inadequate for income below $25,000, less than high school education, Black adults and the combined other/multiracial group under the stated assumptions. The exact male/female requirements differ because their weight distributions differ.'),
        p('For Black adults, the five-year sample has 162 men and 154 women, compared with projected requirements of 525 and 586. Income below $25,000 has 208 men and 338 women, compared with 490 and 547 required. These are planning projections, not estimates of the intersectional smoking rates.'),
        note('Equivalent years assumes the 2021–2025 annual yield continues. Polk adults/year is the total completed adult sample required for a five-year pool at unchanged cell shares; the current yield is about 983/year. It is not an additional number to add to the current sample. Requirements are rounded up. Long equivalent windows are warnings about insufficient yield, not recommendations to pool decades.')),
    page('Sample needed for quit attempts by sex within groups',
        p('The quit-attempt goal is approximately ±10 points per sex cell. The denominator is current smokers with valid quit answers in the questionnaire frame. The sample is reduced by smoking prevalence, split forms in 2022/2024 and missing responses, so adult sample needs are much larger.'),
        tab(['Group','Have M / F over 5 yr','Need M / F over 5 yr','Both meet?','Equivalent years','Polk adults/year'],planning_rows('quit_precision_10pp'),[1.45,1.1,1.1,.65,.8,1]),
        p('Even the White non-Hispanic cells are near the planning threshold. Most other groups have far too few valid smoker responses for precise sex-specific quit-attempt estimates. For Black adults, only 20 valid responses per sex are available; the projected requirement is 162 men and 203 women. Less than high school education has 29 male and 18 female responses, compared with 147 and 166 required.'),
        p('Improving subgroup surveillance would require targeted increases in completed interviews and adequate quit-question coverage, rather than relying on very long historical pools. Table sample_size_cells.csv gives the additional completed cell interviews needed, alternative design effects and secondary power targets.'),
        note('Projections assume current subgroup composition, marginal smoking prevalence, valid-response yield and questionnaire mix. They do not include the number of people who must be contacted. A future sampling plan should budget nonresponse and fielding costs separately.')),
    page('Technical appendix: data, geography and estimation',
        tab(['Outcome / years','Definition or field','Weight'],[
            ['Smoking, 2011–2025','Current cigarettes; _SMOKER3 categories 1/2','_LLCPWT'],
            ['Quit, 2011–2020','STOPSMK2, 1=yes / 2=no','_LLCPWT'],['Quit, 2021','SATQ21','_LLCPWT'],
            ['Quit, 2022','SACUQ2, form 1','_LCPWTV1'],['Quit, 2023','SACUQ2, forms 1+2','Version weight × full-form sample fraction'],
            ['Quit, 2024','SACUQ2, form 2','_LCPWTV2'],['Quit, 2025','SATQ1','_LLCPWT']],[1.25,2,1.5]),
        p('The primary county definition uses region-consistent standardized free-text county names. State county-raking classification supports this choice but can incorporate imputation. Nearby counties are Boone, Dallas, Jasper, Madison, Marion, Story and Warren. Selected other metros are Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott and Woodbury. Iowa overall includes county-unknown records.'),
        p('Ratios apply the eligible final weights, strata _STSTR and PSUs _PSU, with year nested in design identifiers. Domain estimation retains the complete eligible design. Taylor linearization uses centered PSU totals; five source lone-PSU strata use grand-mean centering. Pooled weights are divided by the number of included years, producing population-weighted period estimates rather than equal-year averages.'),
        p('Reported prevalence CIs are nominal 95% logit intervals. Endpoint changes and slopes retain design-based uncertainty. Sex is the binary category released in these files; it does not describe the full range of gender identities. Income categories are nominal, so their real purchasing power changes across years.'),
        note('The former-smoker share among ever smokers is supplied in the tables but is not a quit-attempt success rate. Missing or refused outcomes are excluded from prevalence denominators. Earlier nonresponse sensitivity and county validation remain available in audit_v4. The 2023 single-questionnaire category and the 2021 question transition remain comparability limitations.')),
    page('Technical appendix: planning assumptions and reproducibility',
        h('Precision and power calculations'),
        p('For planning prevalence p and CI half-width h, effective n = 1.96² p(1−p)/h². The RSE ≤0.30 screen requires effective n ≥(1−p)/(0.30² p), and effective n is at least 50. Required actual n is rounded up after multiplying by the planning design effect. These are approximate planning requirements, not a guarantee about a realized CI.'),
        p('The observed full-design effect for each marginal group is n × Var(p)/[p(1−p)]. Its ratio to the marginal Kish effect adjusts each sex cell’s Kish weight effect, with the projected design effect floored at one. This uses full survey-design information without calculating any intersectional prevalence. Kish-only and fixed effects of 1.5 and 2.0 are supplied as sensitivity scenarios. Projected cell effects are assumptions, not directly estimated cell-specific variances.'),
        p('Secondary tables give 80% power, two-sided α=0.05, for an absolute 5-point smoking difference, a 1.5 smoking prevalence ratio, and a 10-point quit-attempt difference. They use equal completed sample sizes per comparison group; the projected requirement ensures both sex cells meet the per-group target. Power is secondary to precision for intervention planning.'),
        h('What to collect next'),
        p('Prioritize better sampling of the smaller demographic groups, consistent quit-question availability, and information on cessation-support access and barriers. Repeat the same descriptive dashboards over time. Co-design outreach with community organizations and collect local service-use feedback to understand why attempts are low or smoking remains high.'),
        h('Reproducibility checks'),
        p('All 38 submitted v5 tables reproduce after path-only adaptation. All 297 NCI reference rows match the current map service exactly. The workflow checks six independent package mean/SE pairs and supplies full covariance-based uncertainty for post-period sex-specific quit slopes. Prior source files are protected by SHA-256 hashes.'),
        note('Source snapshot '+source['source_commit']+'. Notebook: final_v6/Polk_BRFSS_Final_v6.ipynb. Detailed outputs: outputs/tables and outputs/figures. Requirements and raw NCI response hashes are included. A separate audit documents the NCI comparison and execution fixes.')),
    page('Technical appendix: annual smoking by sex',
        tab(['Year','Polk men % (CI)','Polk women % (CI)','Iowa men % (CI)','Iowa women % (CI)'],
            [[str(y)]+[ci(100*r.est,100*r.lo,100*r.hi) for g,s in [('Polk County','Male'),('Polk County','Female'),('Iowa overall','Male'),('Iowa overall','Female')] for r in [smk[smk.year.eq(y)&smk.geo.eq(g)&smk.sex.eq(s)].iloc[0]]] for y in range(2011,2026)], [0.5,1.4,1.4,1.4,1.4]),
        note('Full annual estimates, denominator counts, Kish effective n and imprecision flags for all four geographies are in table13_smoking_annual_by_sex.csv. Annual unweighted overall rates remain in the core tables.')),
    page('References and source records',
        p('1. Iowa BRFSS public-use data, codebooks, questionnaires and analysis versions, 2011–2025. Repository: https://github.com/jsemprini/polk-brfss-test. Reviewed snapshot: '+source['source_commit']+'.'),
        p('2. National Cancer Institute. Current Smoking Prevalence (Age 18+), Small Area Estimates for Cancer-Related Measures. https://sae.cancer.gov/nhis-brfss/estimates/current-smoking.html. Retrieved November 30, 2026. Compared periods: 2011–2013, 2014–2016, 2017–2019 and 2021–2023.'),
        p('3. National Cancer Institute. Methodology for the Model-based Small Area Estimates of Cancer Risk Factors and Screening Behaviors. https://sae.cancer.gov/nhis-brfss/methodology.html. The 2011+ model combines NHIS and BRFSS estimates without the earlier phone-status stratification.'),
        p('4. NCI map data service: Public_SAE/BRFSS_RY2025/MapServer at arcgisproxy01.imsweb.com. County table IDs: 8, 5, 4, 6; state table IDs: 205, 206, 207, 213. Field names explicitly distinguish Current_Both, Current_Male and Current_Female estimates and intervals.'),
        p('Exact query URLs, retrieval date and SHA-256 hashes are in reference/nci_provenance.json. Cached raw JSON replies and a tidy reference CSV make the comparison reproducible without a live website connection.'),
        h('Scope of the final report'),
        p('The report describes smoking burden, trends and quit attempts to guide intervention outreach and improve subgroup surveillance. It does not infer the causes of subgroup differences. Statistical uncertainty informs the confidence placed in a signal, while high burden or limited improvement remains relevant even when a formal difference is not statistically detectable.'))
    ]
    # Separate benchmark audit, rather than embedding a new interpretation dispute in the findings.
    n21=nci[nci.period.eq('2021-2023')&nci.fips.eq(19153)]
    c21=coh[coh.period.eq('2021-2023')]
    a21=agreement[agreement.period.eq('2021-2023')&agreement.sex.eq('Both')].iloc[0]
    audit=[
    page('Independent NCI benchmark audit',
        p('Polk BRFSS v3/v4 estimates and the submitted test_v5 benchmark | November 30, 2026'),
        p('Overall conclusion: the direct BRFSS estimates are broadly on the right track. The submitted v5 NCI reference values are transcribed correctly, and all 38 v5 result tables reproduce. Important corrections concern benchmark coverage, the statewide comparator, interpretation of model differences and the uploaded execution paths.'),
        tab(['Audit question','Finding'],[
            ['Did the 297 v5 NCI values match the official map?','Yes: all point estimates and both CI limits match exactly.'],
            ['Was the requested 2011–2013 period checked in v5?','No. Added all four comparable NCI periods.'],
            ['Was v5’s Iowa NCI value the official state estimate?','No. Its respondent-weighted county average was 12.5%; the published state estimate is 13.9% for 2021–2023.'],
            ['Do both-sexes series broadly agree?','Yes directionally, with expected method differences; this is not exact independent validation.'],
            ['Do the sex-specific discrepancies prove NCI error?','No. Posted values are verified; their lack of arithmetic coherence and disagreement require caution.'],
            ['Does the uploaded v5 notebook run without adaptation?','No. It looks for a reference/ subfolder that was not uploaded, and its badge points to final_v5 rather than test_v5.']],[1.15,2.5]),
        note('The raw BRFSS data continue to come from GitHub. NCI is the explicitly requested published benchmark. No Zenodo source is used. Original folders and source files remain unchanged.')),
    page('Matched-period findings for Polk and Iowa',
        tab(['Period','Polk direct % (CI)','Polk NCI % (CI)','Iowa direct % (CI)','Iowa NCI % (CI)'],ncirows,[.9,1.3,1.3,1.3,1.3]),
        p('Polk’s direct estimate is 19.5% in 2011–2013 and 13.6% in 2021–2023; the corresponding NCI estimates are 21.4% and 11.4%. Both series decline, although their levels and amount of change differ. Neither series should be forced to match the other.'),
        p(f'For 2021–2023, both-sexes county estimates among {int(a21.counties_n100)} counties with at least 100 direct observations have Pearson r={a21.pearson:.3f} and Spearman r={a21.spearman:.3f}. Their mean direct-minus-NCI difference is {a21.mean_difference_pp:.1f} points. The two CIs overlap in all these counties.'),
        p('This strong county ordering is useful reassurance. It does not establish unbiasedness or validate every SE: NCI also uses BRFSS, and its model smooths direct estimates using NHIS and county characteristics. CI overlap is descriptive and does not test equality.'),
        p('V5 states that NHIS adjustment makes NCI values lower as an expected general pattern. The early-period results show why this should not be assumed: direct-minus-NCI differences can be negative or positive. The correct interpretation is an observed difference between methods, not a predetermined adjustment.'),
        note('No NCI window includes 2024 or 2025. The final report aligns years and uses the published Iowa state series. The full 1,200-row comparison is in nci_comparison_all_periods.csv.')),
    page('Verified sex values and the limit of coherence checks',
        tab(['2021–2023 Polk','Direct BRFSS % (CI)','NCI published % (CI)'],
            [[r.sex,ci(r.direct,r.direct_lo,r.direct_hi),ci(r.nci_pct,r.nci_lcl,r.nci_ucl)] for r in n21.itertuples()],[1,1.7,1.7]),
        p(f'V5 correctly flags {int(c21.both_outside_range.sum())} of 99 counties in 2021–2023 where the both-sexes point estimate falls outside the male–female range. The corresponding counts are 10 in 2011–2013, 16 in 2014–2016 and 52 in 2017–2019. These counts reproduce from the official map fields.'),
        p('This is numerical non-coherence if the values are treated as components of one weighted mixture. It does not by itself demonstrate an NCI data error: the published model summaries need not have been estimated with an arithmetic recombination constraint. This audit verifies what is posted but cannot identify why the model outputs differ. Model specification or a publication problem would need to be resolved with NCI documentation beyond these summaries.'),
        p('Likewise, a narrower model CI in a smaller county is not proof of an error; model precision can reflect covariates and information borrowed from other areas rather than only that county’s direct sample. Reversing the direct sex ordering is a discrepancy to investigate, not an automatic reason to delete a published estimate.'),
        p('The final report retains all sex-specific benchmark comparisons transparently. Direct survey estimates remain the basis of the sex-specific intervention discussion, with the NCI discrepancy disclosed. It does not claim that NCI verifies the Polk male–female difference.'),
        note('The 297 stored 2021–2023 values have zero difference from the current map-service point estimates and CI limits. Fields are explicitly named by sex. No sex-label swap or rounding correction was required.')),
    page('Corrections to the benchmark and execution workflow',
        h('Use the published state comparator'),
        p('V5 averages NCI county estimates using weighted respondents with text-assigned counties and observed smoking. For 2021–2023 this produces Iowa values of 12.5% overall, 13.6% for men and 11.9% for women. The actual published state estimates are 13.9%, 14.9% and 12.6%. The county average is not the official state estimate, even if the reference county values are correct.'),
        p('The corrected comparison queries the separate NCI state tables. Analysis-specific nearby and metro group averages are not presented as official NCI estimates. Their direct BRFSS group estimates remain available.'),
        h('Fix the supplied layout'),
        p('The uploaded NCI CSV sits at test_v5/nci_sae_county_2021_2023.csv. The notebook searches for reference/nci_sae_county_2021_2023.csv next to its helper, so no candidate passes and setup raises StopIteration. Its badge also links to the absent final_v5 folder. The reproduction adapts input/output paths only; the new notebook names final_v6 and its helper explicitly.'),
        h('Preserve the accepted estimator correction'),
        p('The v5 helper retains the old post_slope row with missing SE/CI/p. The final helper incorporates the accepted v4 covariance contrast, and the sex-specific segmented results expose complete uncertainty. Primary smoking and quit-attempt point estimates are unchanged.'),
        note('Mandatory independent-package checks replace the broad catch-and-skip behavior. Six matched means/SEs pass. All 38 v5 CSV tables reproduce at rtol=1e-10 and atol=1e-12 after the path adapters. The expanded published benchmark table is intentionally different from v3’s shorter benchmark table.')),
    page('Evidence, sample planning and audit closure',
        h('Evidence retained'),
        p('Cached raw replies cover 99 counties and Iowa statewide, three sex categories and four periods: 1,200 comparison records. Provenance records the exact table IDs, query fields, source URLs and hashes. It is possible to rerun the audit from the cache without using the interactive map.'),
        h('Sample-size planning refinements'),
        p('V5’s Kish calculations are reasonable weight-only approximations. Household PSUs do not eliminate the effects of stratification, so they are not complete survey design effects. The final planning uses marginal full-design effects to project cell factors and provides the Kish and fixed-factor alternatives.'),
        p('Precision targets also enforce the analyst minimum effective n and RSE screen. This matters for low-prevalence groups where a ±5-point interval alone may have poor relative precision. No sex-by-demographic prevalence is calculated. Raw counts and projected requirements are reported separately, and long equivalent pooling windows are not recommendations.'),
        h('Closure'),
        p('The NCI check supports the broad smoking trajectory without proving equality of methods or resolving every sex-specific discrepancy. The final findings focus on intervention priorities, include sex-specific results with uncertainty, and give concrete precision-based sample requirements. All new work is under final_v6.'),
        note('Input snapshot '+source['source_commit']+'. Files: reproduce_v5.py, retrieve_nci.py, brfss_v6.py, analysis_v6.py, Polk_BRFSS_Final_v6.ipynb, reference/nci_provenance.json and outputs/validation.json. Sources: NCI current-smoking map and methodology page; GitHub test_v3, audit_v4, test_v5 and repository raw BRFSS files.'))
    ]
    audit.insert(4,page('Review of the uploaded narrative reports',
        p('The additional v5 audit and findings documents were checked against the same source tables and the newly retrieved NCI data. Their broad intervention priorities are retained. The following statements need correction or qualification.'),
        tab(['Source statement','Verified correction'],[
            ['NCI audit, page 6: no NCI state value is posted','NCI publishes a separate Iowa state estimate. For 2021–2023 it is 13.9%, not the 12.5% approximate county average. Polk is 2.5 points lower than the published state value, not 1.1.'],
            ['NCI audit: county ordering is the same within groups','Ordering is close, not identical. Direct Boone 17.6% exceeds Marion 17.4%; NCI Boone 14.6% is below Marion 15.4%. Black Hawk and Scott also reverse order.'],
            ['Findings, page 5: high attempts imply a gap in staying quit','The attempt denominator includes only current smokers and excludes successful recent quitters. The data do not identify this mechanism.'],
            ['Findings: approximately 44,700 Polk adults smoke','This is the weighted total within the reconstructed text domain. Use it with that qualification; it is not an independently verified official county population count.'],
            ['Findings: clinic records as a practical quit-data source','Clinic records can inform service users and barriers. They do not directly replace a representative population survey for sex-by-group quit-attempt prevalence.']],[1.1,2.25]),
        p('The 54 exact matches and 55 matches within 0.1 point out of 57 Iowa publication comparisons reproduce computationally. The 2011 difference remains unexplained. The independent external-data verification in this audit focuses on the NCI map; the Iowa comparison arithmetic is not a new source-by-source verification of every cited publication.'),
        note('Reviewed documents: Polk BRFSS Audit Against Published Estimates (NCI and Iowa BRFSS), 9 pages; Smoking and Quit Attempts in Polk County, 2011–2025 Who to Reach, 10 pages. Both are preserved in test_v5 at input snapshot '+source['source_commit']+'.')))
    brief=[page('Polk smoking and quit attempts: intervention highlights',
        p('Iowa BRFSS 2011–2025 | Final version 6 | November 30, 2026'),
        p('Smoking declined, but substantial burden remains in groups that should receive focused outreach. Statistical significance supports interpretation; it does not determine who merits services.'),
        tab(['Priority group','Recent smoking %','Why it matters'],[
            ['Income <$25,000','27.8','High burden; quit attempts 42.6%'],['Less than high school','24.7','High burden despite improvement'],
            ['High school graduates','19.2','39% of weighted Polk smokers'],['Black, non-Hispanic adults','21.7','Little net improvement; quit estimate sparse'],
            ['Frequent mental distress','22.9','Quit attempts 40.6%'],['Adults aged 45–64','16–17','Low attempts at 45–54; slow decline at 55–64']],[1.4,.8,1.9]),
        h('Sex-specific findings'),
        p('Smoking fell from 22.8% to 13.0% among men and from 16.7% to 10.9% among women between 2011–2013 and 2023–2025. In 2021–2025, smoking was 14.6% for men and 10.9% for women. Quit attempts were similar: 46.3% for men and 46.9% for women, with wide intervals. Men account for 56% of weighted smokers; sustained access remains important for women too.'),
        h('What sample would allow finer sex stratification?'),
        p('For smoking within Black adults, a five-year sample has 162 men and 154 women; projected needs are 525 and 586 for approximately ±5-point precision. For income <$25,000, 208 men and 338 women are available versus 490 and 547 required. Quit attempts need substantially more valid smoker interviews: Black adults have 20 per sex versus projected needs of 162 men and 203 women for ±10 points. No intersectional outcome estimates were calculated.'),
        h('Published cross-check and next steps'),
        p('NCI and direct BRFSS estimates agree on the broad decline. For Polk in 2021–2023, direct smoking was 13.6% versus NCI’s 11.4%; their intervals overlap. NCI is model-based and shares BRFSS input, so this is contextual reassurance. Work with community, education and behavioral-health partners to assess cessation-support access and barriers, while improving sampling of smaller groups.'),
        note('Recent = 2021–2025 unless stated. Groups overlap; shares cannot be added. Quit attempts describe current smokers, not successful quitting. The 2021 questionnaire transition affects long-run quit comparisons. Sample requirements are assumption-based projections of completed interviews. Sources, CIs and full methods: final_v6 in github.com/jsemprini/polk-brfss-test.'))]
    for name,pages in [('Polk_BRFSS_Final_Findings',findings),('Polk_BRFSS_NCI_Audit',audit),('Polk_BRFSS_One_Page_Brief',brief)]:
        write_docx(pages,R/f'{name}.docx',brief=len(pages)==1);write_pdf(pages,R/f'{name}.pdf',brief=len(pages)==1);write_md(pages,R/f'{name}.md')
        print(name,len(pages),'logical pages')
    return {'findings_pages':len(findings),'audit_pages':len(audit),'brief_pages':1}

if __name__=='__main__':build()
