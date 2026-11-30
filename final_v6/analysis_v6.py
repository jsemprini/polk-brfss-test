"""NCI benchmarks, sex-specific uncertainty, and counts-only stratification planning."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from scipy.stats import norm
import brfss_v6 as bp
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
GEO=['Polk County','Nearby counties','Other metro counties','Iowa overall']
SEX=['Male','Female']
RECENT=list(range(2021,2026))

def save(d,name,out):
    d.to_csv(Path(out)/'tables'/f'{name}.csv',index=False)
    return d

def check_inputs():
    m=json.loads((BASE/'input_manifest.json').read_text())
    for p,h in m['files'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    return len(m['files'])

def validate_package(df,dq,out):
    from samplics.estimation import TaylorEstimator
    from samplics.utils.types import PopParam
    rows=[];old=bp.LONELY_PSU
    try:
        bp.LONELY_PSU='certainty'
        for yr,var,frame in [(2011,'current_smoker',df),(2019,'quit_attempt',dq),(2022,'quit_attempt',dq),
                             (2023,'quit_attempt',dq),(2024,'quit_attempt',dq),(2025,'current_smoker',df)]:
            x=frame[frame.year.eq(yr)];x=x[x.groupby('stratum').psu.transform('size')>1]
            m=x.geo.eq('Polk County').to_numpy();r=bp.domain_mean(x,var,m)
            e=TaylorEstimator(PopParam.mean)
            e.estimate(y=x[var].fillna(0).to_numpy(),samp_weight=x.w.to_numpy(),stratum=x.stratum.to_numpy(),
                psu=x.psu.to_numpy(),domain=np.where(m&x[var].notna().to_numpy(),'polk','other'),remove_nan=False)
            delta=max(abs(r['est']-e.point_est['polk']),abs(r['se']-e.stderror['polk']))
            assert delta<1e-10
            rows.append(dict(year=yr,outcome=var,est_mine=r['est'],est_samplics=e.point_est['polk'],
                se_mine=r['se'],se_samplics=e.stderror['polk'],max_abs_diff=delta))
    finally:bp.LONELY_PSU=old
    return save(pd.DataFrame(rows),'tableA4_samplics_validation',out)

def benchmark(df,out):
    from retrieve_nci import retrieve
    nci=retrieve();rows=[]
    for period,ng in nci.groupby('period',sort=True):
        y0,y1=map(int,period.split('-'));d=bp.pooled(df,range(y0,y1+1))
        for r in ng.itertuples():
            m=(np.ones(len(d),bool) if r.geography=='state' else bp.mask(d,'county_fips',r.fips-19000))
            if r.sex!='Both':m=m&bp.mask(d,'sex',r.sex)
            a=bp.domain_mean(d,'current_smoker',m);lo,hi=bp.logit_ci(a['est'],a['se'])
            rows.append(dict(period=period,geography=r.geography,county=r.county,fips=r.fips,sex=r.sex,
                n=a['n'],neff=a['neff'],direct=100*a['est'],direct_lo=100*float(lo),direct_hi=100*float(hi),
                nci_pct=r.nci_pct,nci_lcl=r.nci_lcl,nci_ucl=r.nci_ucl,diff_pp=100*a['est']-r.nci_pct,
                cis_overlap=float(lo)*100<=r.nci_ucl and float(hi)*100>=r.nci_lcl))
    cmp=save(pd.DataFrame(rows),'nci_comparison_all_periods',out)
    save(cmp[cmp.fips.isin([19000,19153])],'nci_polk_iowa_all_periods',out)
    summary=[]
    for (per,sex),g in cmp[cmp.geography.eq('county')].groupby(['period','sex']):
        x=g[g.n>=100]
        summary.append(dict(period=per,sex=sex,counties_n100=len(x),pearson=x.direct.corr(x.nci_pct),
            spearman=x.direct.corr(x.nci_pct,method='spearman'),mean_difference_pp=x.diff_pp.mean(),
            median_difference_pp=x.diff_pp.median(),ci_overlap_pct=100*x.cis_overlap.mean()))
    save(pd.DataFrame(summary),'nci_agreement_summary',out)
    old=pd.read_csv(ROOT/'test_v5/nci_sae_county_2021_2023.csv')
    ng=nci[nci.geography.eq('county')&nci.period.eq('2021-2023')]
    m=old.merge(ng,on=['period','sex','fips'],suffixes=('_v5','_live'),validate='one_to_one')
    assert len(m)==297
    for c in ['nci_pct','nci_lcl','nci_ucl']:assert np.allclose(m[c+'_v5'],m[c+'_live'],atol=1e-12,rtol=0)
    save(m.drop(columns=['source_v5','source_live']),'nci_v5_reference_verification',out)
    coh=[]
    for per,g in nci[nci.geography.eq('county')].groupby('period'):
        w=g.pivot(index='fips',columns='sex',values='nci_pct')
        outside=(w.Both<w[['Male','Female']].min(axis=1))|(w.Both>w[['Male','Female']].max(axis=1))
        for f in w.index:coh.append(dict(period=per,fips=f,both=w.loc[f,'Both'],male=w.loc[f,'Male'],female=w.loc[f,'Female'],both_outside_range=bool(outside.loc[f])))
    save(pd.DataFrame(coh),'nci_sex_coherence_all_periods',out)
    return cmp

def add_sex_uncertainty(df,dq,out):
    rows=[]
    for geo in GEO:
        for sex in SEX:
            f=lambda d,geo=geo,sex=sex:bp.geo_masks(d)[geo]&bp.mask(d,'sex',sex)
            r=bp.segmented_trend(dq,'quit_attempt',f)
            for term in ['year_c','post','post_x_year','post_slope']:
                s=r.loc[term]
                rows.append(dict(geo=geo,sex=sex,term=term,estimate_pp=100*s['coef'],se_pp=100*s.se,
                    lo_pp=100*s.lo,hi_pp=100*s.hi,p=s.p))
    result=save(pd.DataFrame(rows),'sex_quit_segmented_full_uncertainty',out)
    assert result[['estimate_pp','se_pp','lo_pp','hi_pp','p']].notna().all().all()
    # Add annual quit estimates for completeness; five-year periods are the reporting focus.
    rows=[]
    for yr in bp.YEARS:
        d=dq[dq.year.eq(yr)]
        for geo in GEO:
            for sex in SEX:
                r=bp.domain_mean(d,'quit_attempt',bp.geo_masks(d)[geo]&bp.mask(d,'sex',sex));lo,hi=bp.logit_ci(r['est'],r['se'])
                rows.append(dict(year=yr,geo=geo,sex=sex,est=r['est'],se=r['se'],lo=float(lo),hi=float(hi),n=r['n'],neff=r['neff'],
                    flag=bp.flag(r['n'],r['se'],r['est'],neff=r['neff'])))
    save(pd.DataFrame(rows),'quit_annual_by_sex',out)
    return result

def sample_sizes(df,dq,levels,out):
    """Counts and planning inputs only: never estimate any sex-by-demographic prevalence.

    Project each cell's design effect from its Kish effect and the ratio of full-design
    to Kish effects for the corresponding marginal group. Floor at one for planning.
    Also show the unmodified Kish approach from v5 and fixed 1.5/2.0 scenarios.
    """
    p=bp.pooled(df,RECENT);q=bp.pooled(dq,RECENT)
    pk=bp.mask(p,'geo','Polk County');qk=bp.mask(q,'geo','Polk County')
    polk_n=int((pk&p.current_smoker.notna()).sum());annual_n=polk_n/5
    global_quit=bp.domain_mean(q,'quit_attempt',qk)['est']
    targets={
        'smoking_precision_5pp':('smoking',lambda x:bp.n_for_halfwidth(x,.05)),
        'smoking_screen':('smoking',lambda x:max(50,bp.n_for_rse(x,.30))),
        'smoking_difference_5pp':('smoking',lambda x:bp.n_two_prop(x-.025,x+.025)),
        'smoking_ratio_1_5':('smoking',lambda x:bp.n_two_prop(.8*x,1.2*x)),
        'quit_precision_10pp':('quit',lambda x:bp.n_for_halfwidth(x,.10)),
        'quit_difference_10pp':('quit',lambda x:bp.n_two_prop(x-.05,x+.05))}
    rows=[];marginals=[]
    for var in ['income','education','race_eth']:
        for level in levels[var]:
            if level=='Not reported':continue
            marg={}
            for outcome,frame,y,base_mask in [('smoking',p,'current_smoker',pk),('quit',q,'quit_attempt',qk)]:
                mm=base_mask&bp.mask(frame,var,level)&frame[y].notna().to_numpy()
                r=bp.domain_mean(frame,y,mm)
                deff=r['n']*r['se']**2/(r['est']*(1-r['est']))
                kish=bp.kish_deff(frame.loc[mm,'w'])
                marg[outcome]=(r,deff,kish)
                marginals.append(dict(variable=var,level=level,outcome=outcome,marginal_n=r['n'],marginal_p=r['est'],
                    full_design_deff=deff,kish_deff=kish,design_to_kish_ratio=deff/kish))
            planning_p=marg['smoking'][0]['est']
            for sex in SEX:
                a=pk&bp.mask(p,var,level)&bp.mask(p,'sex',sex)&p.current_smoker.notna().to_numpy()
                b=qk&bp.mask(q,var,level)&bp.mask(q,'sex',sex)&q.quit_attempt.notna().to_numpy()
                na,nb=int(a.sum()),int(b.sum())
                cell_kish={'smoking':bp.kish_deff(p.loc[a,'w']),'quit':bp.kish_deff(q.loc[b,'w'])}
                for target,(outcome,fn) in targets.items():
                    assumed_p=planning_p if outcome=='smoking' else global_quit
                    effective=max(50.,fn(assumed_p),bp.n_for_rse(assumed_p,.30))
                    r,deff,kish=marg[outcome]
                    projected=max(1.,cell_kish[outcome]*deff/kish)
                    have=na if outcome=='smoking' else nb
                    for scenario,factor in [('projected_design',projected),('kish_only',cell_kish[outcome]),('fixed_deff_1_5',1.5),('fixed_deff_2_0',2.)]:
                        need=int(np.ceil(max(50.,effective*factor)))
                        share=have/polk_n
                        rows.append(dict(variable=var,level=level,sex=sex,target=target,outcome=outcome,scenario=scenario,
                            planning_p=assumed_p,design_effect=factor,required_effective_n=effective,required_actual_n=need,
                            current_adults_5yr=na,current_quit_respondents_5yr=nb,current_denominator_5yr=have,
                            current_denominator_per_year=have/5,met_with_5yr_pool=have>=need,
                            additional_cell_n=max(0,need-have),equivalent_years=5*need/have if have else np.inf,
                            annual_polk_n_for_5yr=int(np.ceil(need/(5*share))) if share else np.inf,
                            current_annual_polk_n=annual_n,required_cell_n_per_year=need/5))
    result=save(pd.DataFrame(rows),'sample_size_cells',out)
    save(pd.DataFrame(marginals),'sample_size_marginal_design_effects',out)
    summary=result.groupby(['variable','level','target','scenario'],sort=False).agg(
        min_current_cell_n=('current_denominator_5yr','min'),max_current_cell_n=('current_denominator_5yr','max'),
        min_required_cell_n=('required_actual_n','min'),max_required_cell_n=('required_actual_n','max'),
        max_additional_cell_n=('additional_cell_n','max'),met_both_sexes=('met_with_5yr_pool','all'),
        equivalent_years=('equivalent_years','max'),annual_polk_n_for_5yr=('annual_polk_n_for_5yr','max')).reset_index()
    save(summary,'sample_size_summary',out)
    assert result.required_actual_n.ge(50).all()
    assert np.allclose(result.required_actual_n/5,result.required_cell_n_per_year)
    return result

def enrich_targeting(tm,sub_smk,sub_qa,out):
    tm=tm.rename(columns={'smokers_per_year':'weighted_text_domain_smokers_average_year'}).copy()
    reverse={'Race/ethnicity':'race_eth','Household income':'income','Education':'education','Age':'age_group',
        'Sex':'sex','Frequent mental distress':'freq_mental_distress'}
    for key,frame in [('smoking',sub_smk),('quit',sub_qa)]:
        x=frame[frame.period.eq('2021–2025')]
        for field in ['lo','hi','n','neff']:
            vals=[]
            for r in tm.itertuples():
                a=x[x.variable.eq(reverse[r.variable])&x.level.eq(r.level)].iloc[0]
                vals.append(float(a[field])*(100 if field in ['lo','hi'] else 1))
            tm[key+'_'+field]=vals
    save(tm,'targeting_matrix_with_uncertainty',out)
    return tm

def figures(out):
    import matplotlib.pyplot as plt
    out=Path(out);td=out/'tables';fd=out/'figures'
    def export(fig,name):
        fig.savefig(fd/f'{name}.png',dpi=240,bbox_inches='tight');fig.savefig(fd/f'{name}.svg',bbox_inches='tight');plt.close(fig)
    cols={'Male':'#1263a3','Female':'#bc4668'}
    # Three geographic comparisons include uncertainty for both series.
    a=pd.read_csv(td/'table13_smoking_annual_by_sex.csv')
    fig,axes=plt.subplots(1,3,figsize=(13,4.1),sharey=True)
    for ax,geo in zip(axes,GEO[1:]):
        for sex,col in cols.items():
            for g,ls,alpha in [('Polk County','-',.12),(geo,'--',.055)]:
                z=a[a.geo.eq(g)&a.sex.eq(sex)]
                ax.plot(z.year,100*z.est,color=col,ls=ls,lw=1.8,label=f'{sex}, '+('Polk' if g=='Polk County' else 'comparison'))
                ax.fill_between(z.year,100*z.lo,100*z.hi,color=col,alpha=alpha,lw=0)
        ax.set_title(geo);ax.set_xticks([2011,2015,2020,2025]);ax.set_ylim(0,32)
    axes[0].set_ylabel('Adults currently smoking (%)');axes[1].legend(fontsize=7,ncol=2,loc='upper right')
    fig.suptitle('Smoking by sex: Polk and comparison areas');fig.tight_layout();export(fig,'sex_smoking_trends')
    s=pd.read_csv(td/'table13b_period_estimates_by_sex.csv');s=s[s.outcome.eq('Quit attempt')]
    fig,axes=plt.subplots(1,4,figsize=(13,3.6),sharey=True)
    for ax,geo in zip(axes,GEO):
        for sex,col in cols.items():
            z=s[s.geo.eq(geo)&s.sex.eq(sex)].copy();x=np.arange(len(z)) + (-.05 if sex=='Male' else .05)
            ax.errorbar(x,z.est_pct,yerr=[z.est_pct-z.lo,z.hi-z.est_pct],color=col,fmt='o-',capsize=3,label=sex)
        ax.set_title(geo,fontsize=10);ax.set_xticks(range(3));ax.set_xticklabels(['2011–15','2016–20','2021–25'],fontsize=8);ax.set_ylim(20,80)
        ax.axvline(1.5,color='#aaaaaa',lw=1,ls=':')
    axes[0].set_ylabel('Current smokers with a quit attempt (%)');axes[-1].legend(fontsize=8)
    fig.suptitle('Quit attempts by sex and period; dotted line marks the questionnaire transition');fig.tight_layout();export(fig,'sex_quit_periods')
    n=pd.read_csv(td/'nci_polk_iowa_all_periods.csv');n=n[n.sex.eq('Both')]
    fig,axes=plt.subplots(1,2,figsize=(9,3.6),sharey=True)
    for ax,fips in zip(axes,[19153,19000]):
        z=n[n.fips.eq(fips)].sort_values('period');x=np.arange(4)
        for offset,prefix,lab,col in [(-.08,'direct','Direct BRFSS','#1263a3'),(.08,'nci','NCI model','#bd6a22')]:
            val=z.direct if prefix=='direct' else z.nci_pct;lo=z.direct_lo if prefix=='direct' else z.nci_lcl;hi=z.direct_hi if prefix=='direct' else z.nci_ucl
            ax.errorbar(x+offset,val,yerr=[val-lo,hi-val],fmt='o-',capsize=3,label=lab,color=col)
        ax.set_title('Polk County' if fips==19153 else 'Iowa statewide');ax.set_xticks(x);ax.set_xticklabels(['2011–13','2014–16','2017–19','2021–23'],fontsize=8);ax.set_ylim(5,30)
    axes[0].set_ylabel('Current smoking (%)');axes[1].legend(fontsize=8);fig.tight_layout();export(fig,'nci_period_benchmark')
    tm=pd.read_csv(td/'targeting_matrix_with_uncertainty.csv')
    select=[('Household income','<$25k'),('Household income','$25k-<50k'),('Education','Less than high school'),
        ('Education','High school graduate'),('Race/ethnicity','Black, non-Hispanic'),('Age','45-54'),('Age','55-64'),
        ('Frequent mental distress','14+ days'),('Sex','Male')]
    z=pd.DataFrame([tm[tm.variable.eq(v)&tm.level.eq(l)].iloc[0] for v,l in select]);labels=['Income <$25k','Income $25k–<50k','Less than high school','High school graduate','Black, non-Hispanic','Age 45–54','Age 55–64','Frequent mental distress','Male']
    fig,axes=plt.subplots(1,2,figsize=(10.2,4.8),sharey=True);yy=np.arange(len(z))
    for ax,prefix,val,ref,col,title in [(axes[0],'smoking','prev_2021_25',12.719559,'#1263a3','Smoking prevalence'),(axes[1],'quit','quit_2021_25',46.577041,'#bc4668','Quit attempts among smokers')]:
        ax.errorbar(z[val],yy,xerr=[z[val]-z[prefix+'_lo'],z[prefix+'_hi']-z[val]],fmt='o',capsize=3,color=col)
        ax.axvline(ref,color='#777777',ls='--',lw=1);ax.set_title(title);ax.set_xlabel('Percent and 95% CI')
    axes[0].set_yticks(yy);axes[0].set_yticklabels(labels);axes[0].invert_yaxis();fig.tight_layout();export(fig,'intervention_priority_groups')
    return 'Four final figures saved as PNG and SVG'

def finalize_checks(out):
    out=Path(out);n=check_inputs()
    assert pd.read_csv(out/'tables/v5_reproduction.csv').status.eq('PASS').all()
    s=pd.read_csv(out/'tables/sex_quit_segmented_full_uncertainty.csv');assert np.isfinite(s.se_pp).all()
    import zipfile
    keys=['table2_smoking_annual','table3_quit_attempt_annual','table4_quit_ratio_annual',
          'table5b_period_estimates','table6_polk_smoking_by_subgroup','table7_polk_quit_attempt_by_subgroup',
          'table8_polk_quit_ratio_by_subgroup','table9_polk_disparity_gaps']
    comparisons=[]
    with zipfile.ZipFile(ROOT/'test_v3/tables.zip') as z3, zipfile.ZipFile(ROOT/'test_v5/tables.zip') as z5:
        for key in keys:
            final=pd.read_csv(out/'tables'/f'{key}.csv')
            for label,other in [('v3',pd.read_csv(z3.open('tables/'+key+'.csv'))),
                                ('v4',pd.read_csv(ROOT/'audit_v4/outputs/tables'/f'{key}.csv')),
                                ('v5',pd.read_csv(z5.open('tables/'+key+'.csv')))]:
                pd.testing.assert_frame_equal(final,other,check_exact=False,rtol=1e-10,atol=1e-12)
                comparisons.append(dict(table=key,source=label,status='PASS'))
    save(pd.DataFrame(comparisons),'v3_v4_v5_primary_comparison',out)
    j={'status':'PASS','protected_files':n,'v5_tables_reproduced':38,'nci_v5_rows_verified':297,
        'nci_periods':4,'mandatory_samplics_checks':6,'sex_by_demographic_prevalences_estimated':False,
        'primary_result_table_comparisons':len(comparisons),
        'planning_design_effect':'Projected from full marginal design effect and cell Kish factor; scenarios supplied'}
    (out/'validation.json').write_text(json.dumps(j,indent=2)+'\n');return j
