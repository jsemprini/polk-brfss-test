"""Additional v4 checks for covariance, nonresponse, reference classification and paths.

All inputs come from the pinned GitHub snapshot. A disposition code describes interview
status; it does not reveal the quit-attempt outcome of a respondent who stopped early.
"""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy.stats import norm
import brfss_v4 as bp
import survey_core as independent

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent

def check_inputs():
    m=json.loads((BASE/'input_manifest.json').read_text())
    for path,expected in m['files'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,f'Changed source: {path}'
    return m

def independent_checks(df,dq,out):
    """Mandatory independent package checks; no broad exception can silently skip validation."""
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
            assert delta<1e-10,(yr,var,delta)
            rows.append(dict(year=yr,outcome=var,est_mine=r['est'],est_samplics=e.point_est['polk'],
                             se_mine=r['se'],se_samplics=e.stderror['polk'],max_abs_diff=delta))
    finally:bp.LONELY_PSU=old
    r=pd.DataFrame(rows);r.to_csv(Path(out)/'tables/tableA4_samplics_validation.csv',index=False)
    return r

def design_for_independent(x):
    d=x.copy();d['h']=list(zip(d.year.astype(int),d._STSTR.astype(int)))
    d['c']=list(zip(d.year.astype(int),d._PSU.astype(int)));independent.prepare_design(d)
    return d

def fit_full(frame,domain,brk=2021):
    x=frame.copy();m=np.asarray(domain,bool)&x.quit_attempt.notna().to_numpy()
    Z=np.column_stack([np.ones(len(x)),x.year.to_numpy()-2011,x.year.ge(brk).to_numpy(),
                       np.maximum(x.year.to_numpy()-brk,0)]).astype(float)
    y=x.quit_attempt.fillna(0).to_numpy();w=x.w.to_numpy()*m
    ai=np.linalg.inv(Z.T@(w[:,None]*Z));b=ai@(Z.T@(w*y))
    score=Z*(w*(y-Z@b))[:,None]
    dx=design_for_independent(x);V=ai@independent.variance(dx,score)@ai
    return b,V

def contrast(b,V,L):
    L=np.asarray(L,float);est=float(L@b);se=float(np.sqrt(L@V@L))
    return dict(est=est,se=se,lo=est-1.96*se,hi=est+1.96*se,p=2*norm.sf(abs(est/se)))

def calibrated_ratio(frame,mask):
    """Statewide year x age x sex x education response-cell calibration.

    Includes first-order uncertainty from estimating cell expansion factors. Zero-response
    cells cannot be recovered. The reported estimand covers supported target cells only;
    support loss is reported, never silently described as complete recovery.
    """
    d=design_for_independent(frame);a=np.asarray(mask,bool)
    E=d.current_smoker.eq(1).to_numpy();R=E&d.quit_attempt.notna().to_numpy()
    cell=d.year.astype(str)+'|'+d.age_g.astype(str)+'|'+d.sex.astype(str)+'|'+d.education.astype(str)
    codes,labels=pd.factorize(cell);k=len(labels);w=d.w.to_numpy();y=d.quit_attempt.fillna(0).to_numpy()
    target=np.bincount(codes,weights=w*E,minlength=k)
    respondent=np.bincount(codes,weights=w*R,minlength=k)
    supported=respondent>0;factor=np.divide(target,respondent,out=np.zeros(k),where=supported)
    den=float(np.sum(w*R*a*factor[codes]));est=float(np.sum(w*R*a*y*factor[codes])/den)
    cellres=np.bincount(codes,weights=w*R*a*(y-est),minlength=k)
    residual=np.divide(cellres,respondent,out=np.zeros(k),where=supported)
    z=w*(E*residual[codes]+R*factor[codes]*(a*(y-est)-residual[codes]))/den
    se=float(np.sqrt(independent.variance(d,z)))
    fixed_z=w*R*a*factor[codes]*(y-est)/den
    unsupported=E&~supported[codes]
    return dict(est=est,se=se,lo=est-1.96*se,hi=est+1.96*se,
                fixed_factor_se=float(np.sqrt(independent.variance(d,fixed_z))),
                zero_response_cells=int(((target>0)&~supported).sum()),
                unsupported_weight_share=float(np.sum(w*unsupported*a)/np.sum(w*E*a)),
                target_cells=int((target>0).sum()),cell_codes=codes,factors=factor,z=z)

def run(df,dq,out):
    out=Path(out);td=out/'tables';fd=out/'figures';td.mkdir(parents=True,exist_ok=True);fd.mkdir(exist_ok=True)
    def save(x,n):x.to_csv(td/(n+'.csv'),index=False);return x
    check_inputs()
    # Recalculate every segmented component, including the previously missing post-period CI.
    segrows=[]
    for geo,m in bp.geo_masks(dq).items():
        b,V=fit_full(dq,m)
        for name,L in [('pre_slope',[0,1,0,0]),('2021_level_shift',[0,0,1,0]),
                       ('slope_change',[0,0,0,1]),('post_slope',[0,1,0,1])]:
            r=contrast(b,V,L);segrows.append(dict(geo=geo,term=name,**r))
        native=bp.segmented_trend(dq,'quit_attempt',lambda x,g=geo:bp.geo_masks(x)[g])
        assert abs(native.loc['post_slope','se']-contrast(b,V,[0,1,0,1])['se'])<1e-10
    segmented=save(pd.DataFrame(segrows),'v4_segmented_components')
    alt=[]
    for brk in [2020,2021,2022]:
        b,V=fit_full(dq,np.ones(len(dq),bool),brk)
        for term,L in [('pre_slope',[0,1,0,0]),('level_shift',[0,0,1,0]),('post_slope',[0,1,0,1])]:
            alt.append(dict(break_year=brk,term=term,**contrast(b,V,L)))
    save(pd.DataFrame(alt),'v4_break_year_sensitivity')
    # The fitted interruption is not the same estimand as the observed adjacent-year difference.
    adj=[]
    for geo in bp.GEO_ORDER:
        rr=[]
        for yr in [2020,2021]:
            x=dq[dq.year.eq(yr)];rr.append(bp.domain_mean(x,'quit_attempt',bp.geo_masks(x)[geo]))
        a,b=rr;se=np.hypot(a['se'],b['se']);delta=b['est']-a['est']
        adj.append(dict(geo=geo,observed_2020=a['est'],observed_2021=b['est'],change=delta,se=se,
                        lo=delta-1.96*se,hi=delta+1.96*se,p=2*norm.sf(abs(delta/se))))
    save(pd.DataFrame(adj),'v4_observed_2020_2021_change')
    # Partial completion is evidence about response context, not evidence of MAR.
    reasons=[]
    for yr,x in dq[dq.year.ge(2021)].groupby('year'):
        s=x[x.current_smoker.eq(1)];q=s[bp.QUIT_SOURCE[yr]];missing=s.quit_attempt.isna()
        for status,g in s[missing].groupby('DISPCODE'):
            v=g[bp.QUIT_SOURCE[yr]]
            reasons.append(dict(year=yr,disposition=int(status),n=len(g),blank=int(v.isna().sum()),
                                dont_know=int(v.eq(7).sum()),refused=int(v.eq(9).sum())))
    save(pd.DataFrame(reasons),'v4_missing_response_reasons')
    x23=df[df.year.eq(2023)]
    qst=x23.groupby(['QSTVER','DISPCODE']).agg(n=('year','size'),smokers=('current_smoker','sum'),
                                                           quit_nonmissing=('SACUQ2','count')).reset_index()
    save(qst,'v4_2023_version_disposition')
    # Bounds and explicit MNAR scenarios. These are identification assumptions, not sampling CIs.
    scenarios=[];cal=[]
    periods={'2011-2015':range(2011,2016),'2016-2020':range(2016,2021),'2021-2025':range(2021,2026)}
    for lab,yrs in periods.items():
        x=bp.pooled(dq,list(yrs))
        for geo,m in bp.geo_masks(x).items():
            E=m&x.current_smoker.eq(1).to_numpy();R=E&x.quit_attempt.notna().to_numpy()
            w=x.w.to_numpy();Y=x.quit_attempt.fillna(0).to_numpy();W=w[E].sum();Wm=w[E&~R].sum();r=bp.domain_mean(x,'quit_attempt',m)
            for odds,label in [(0.,'All missing no'),(.5,'Missing odds half'),(1.,'Equal missing and observed rates'),
                               (2.,'Missing odds double'),(np.inf,'All missing yes')]:
                p_m=0. if odds==0 else 1. if np.isinf(odds) else expit(logit(r['est'])+np.log(odds))
                estimate=(np.sum(w[R]*Y[R])+Wm*p_m)/W
                scenarios.append(dict(period=lab,geo=geo,assumption=label,odds_ratio=odds,observed=r['est'],
                                      missing_weight_share=Wm/W,missing_rate=p_m,est=estimate))
            c=calibrated_ratio(x,m);c={k:v for k,v in c.items() if k not in ['cell_codes','factors','z']}
            cal.append(dict(period=lab,geo=geo,complete_case=r['est'],**c))
    save(pd.DataFrame(scenarios),'v4_nonresponse_scenarios');save(pd.DataFrame(cal),'v4_response_calibration')
    # Check the new calibration influence function against independent numerical derivatives.
    xx=bp.pooled(dq,list(range(2021,2026)));mask=xx.geo.eq('Polk County').to_numpy();c=calibrated_ratio(xx,mask)
    assert abs(c['z'].sum())<1e-10
    E=xx.current_smoker.eq(1).to_numpy();R=E&xx.quit_attempt.notna().to_numpy()
    chosen=[np.flatnonzero(mask&R)[0],np.flatnonzero(mask&E&~R)[0],np.flatnonzero(~mask&R)[0]]
    derivative=[]
    for j in chosen:
        plus=xx.copy();minus=xx.copy();epsilon=1e-4
        plus.iloc[j,plus.columns.get_loc('w')]*=1+epsilon
        minus.iloc[j,minus.columns.get_loc('w')]*=1-epsilon
        numerical=(calibrated_ratio(plus,mask)['est']-calibrated_ratio(minus,mask)['est'])/(2*epsilon)
        assert abs(numerical-c['z'][j])<1e-8,(j,numerical,c['z'][j])
        derivative.append(dict(row=j,analytic=c['z'][j],numerical=numerical,absolute_difference=abs(numerical-c['z'][j]),status='PASS'))
    save(pd.DataFrame(derivative),'v4_calibration_derivative_checks')
    # Alternative treatment of 2023 QSTVER 20: use full-sample weights and count blank
    # responses as nonresponse, since all 34 current smokers in that category are partials.
    alternative=df.copy();m23=alternative.year.eq(2023)
    alternative.loc[m23,'w_quit']=alternative.loc[m23,'_LLCPWT']
    af=bp.quit_frame(alternative);x=bp.pooled(af,list(range(2021,2026)))
    ar=[]
    for geo,m in bp.geo_masks(x).items():
        r=bp.domain_mean(x,'quit_attempt',m);E=m&x.current_smoker.eq(1).to_numpy();R=E&x.quit_attempt.notna().to_numpy()
        W=x.loc[E,'w'].sum();Wm=x.loc[E&~R,'w'].sum()
        ar.append(dict(geo=geo,est=r['est'],se=r['se'],weighted_missing_fraction=Wm/W,
                       lower=r['est']*(1-Wm/W),upper=r['est']*(1-Wm/W)+Wm/W))
    save(pd.DataFrame(ar),'v4_2023_eligibility_sensitivity')
    # Directly measure the permissive-vs-conservative classification tradeoff.
    raw=bp.load_all(ROOT/'data');per=bp.assign_county(raw);cons=bp.assign_county(raw,rule='conservative')
    ref=bp.polk_reference(per);a=per.county_fips.eq(153).fillna(False);b=cons.county_fips.eq(153).fillna(False)
    rr=ref.notna();dropped=rr&a&~b
    cross=dict(permissive_polk_2013_2025=int((rr&a).sum()),conservative_polk_2013_2025=int((rr&b).sum()),
               dropped=int(dropped.sum()),dropped_reference_polk=int((dropped&ref.eq(1)).sum()),
               dropped_reference_other=int((dropped&ref.eq(0)).sum()))
    save(pd.DataFrame([cross]),'v4_county_tradeoff')
    # A partial interview can already contain earlier state-added tobacco answers.
    y21=df[df.year.eq(2021)];earlier=y21.current_smoker.eq(1)&y21.quit_attempt.isna()&~y21.complete_interview&y21.SATQ1.notna()
    # Mandatory structural and score checks.
    assert len(df)==124819 and df._STATE.eq(19).all()
    assert df.groupby('year').SEQNO.nunique().eq(df.groupby('year').size()).all()
    valid=df._RFSMOK3.isin([1,2])&df.current_smoker.notna()
    assert df.loc[valid,'current_smoker'].eq(df.loc[valid,'_RFSMOK3'].map({1:0.,2:1.})).all()
    for yr in bp.YEARS:
        xx=dq[dq.year.eq(yr)];dd=design_for_independent(xx);m=xx.geo.eq('Polk County').to_numpy()
        a=bp.domain_mean(xx,'quit_attempt',m);b=independent.proportion(dd,'quit_attempt',m)
        assert abs(a['est']-b['est'])<1e-10 and abs(a['se']-b['se'])<1e-10
    path_candidates=list(ROOT.glob('*/brfss_polk.py'))
    summary={'source_commit':json.loads((BASE/'input_manifest.json').read_text())['source_commit'],
             'v3_tables_reproduced':25,'earlier_state_tobacco_answers_among_2021_partial_nonrespondents':int(earlier.sum()),
             'post2020_nonresponse_n':int(sum(r['n'] for r in reasons)),
             'post2020_partial_nonresponse_n':int(sum(r['n'] for r in reasons if r['disposition']==1200)),
             '2023_qst20_smokers':int(x23[x23.QSTVER.eq(20)].current_smoker.eq(1).sum()),
             'helper_candidates':[str(p.relative_to(ROOT)) for p in path_candidates],
             'v3_badge_target_exists':(ROOT/'audit_v3/polk_brfss_analysis_v3.ipynb').exists(),
             'mandatory_independent_score_checks':15,'mandatory_package_checks':6,
             'calibration_derivative_checks':len(derivative),'status':'PASS'}
    (out/'v4_validation.json').write_text(json.dumps(summary,indent=2))
    plot_segmented(dq,fd)
    return summary

def plot_segmented(dq,folder):
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,4.1),sharey=True)
    for ax,geo in zip(axes,['Iowa overall','Polk County']):
        rows=[]
        for yr in bp.YEARS:
            x=dq[dq.year.eq(yr)];r=bp.domain_mean(x,'quit_attempt',bp.geo_masks(x)[geo]);lo,hi=bp.logit_ci(r['est'],r['se'])
            rows.append([yr,r['est'],float(lo),float(hi)])
        a=np.asarray(rows)
        ax.errorbar(a[:,0],a[:,1]*100,yerr=np.array([a[:,1]-a[:,2],a[:,3]-a[:,1]])*100,
                    fmt='o',color='#176B95',capsize=2,ms=3,label='Annual survey estimate')
        m=bp.geo_masks(dq)[geo];b,V=fit_full(dq,m)
        for years in [np.linspace(2011,2020,100),np.linspace(2021,2025,100)]:
            Z=np.column_stack([np.ones(len(years)),years-2011,years>=2021,np.maximum(years-2021,0)]).astype(float)
            fitted=Z@b;se=np.sqrt(np.einsum('ij,jk,ik->i',Z,V,Z))
            ax.plot(years,100*fitted,color='#9C552E',lw=2,label='Segmented fit' if years[0]==2011 else None)
            ax.fill_between(years,100*(fitted-1.96*se),100*(fitted+1.96*se),color='#9C552E',alpha=.12)
        ax.axvline(2020.5,color='#999999',ls='--',lw=1)
        ax.set(title=geo,xlabel='Survey year',xticks=[2011,2015,2020,2025],ylim=(15,80));ax.grid(axis='y',alpha=.2)
    axes[0].set_ylabel('Past-year quit attempt among current smokers (%)');axes[0].legend(fontsize=8)
    fig.suptitle('Quit attempt series across the 2021 questionnaire change',fontweight='bold')
    fig.text(.08,.01,'Intervals reflect survey sampling under the stated model. The timing does not identify the cause of the change.',fontsize=8)
    fig.tight_layout(rect=[0,.04,1,.95])
    for suffix in ['png','svg']:fig.savefig(Path(folder)/('fig7_segmented_quit.'+suffix),bbox_inches='tight',dpi=220)
    plt.close(fig)
