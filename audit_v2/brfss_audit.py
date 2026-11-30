"""Reproducible Iowa BRFSS audit. Input sources are exclusively the pinned GitHub repository.

Domain ratio estimators and WLS scores use the entire eligible annual survey design.
The 2022 and 2024 quit-attempt designs use the released questionnaire-version weights.
County reconstruction is descriptive and is not validated against restricted county codes.
"""
from pathlib import Path
import difflib
import hashlib
import json
import platform
import sys
import numpy as np
import pandas as pd
from scipy import stats
from county_constants import (IOWA_COUNTIES, COUNTY_KEYS, ALIASES, MISSING_TOKENS,
                              _norm, NEARBY, OTHER_METRO, NEARBY_NARROW,
                              OTHER_METRO_NARROW, STD_POP_2000)

SOURCE_COMMIT = '9221552b25ce50c35b1688181a89643bb7953d43'
YEARS = list(range(2011, 2026))
GEO = ['Polk County', 'Nearby counties', 'Selected other metro counties', 'Iowa overall']
PERIODS = {'2011-2015': list(range(2011,2016)), '2016-2020':list(range(2016,2021)),
           '2021-2025':list(range(2021,2026))}
QA_SOURCES = {**{y:'STOPSMK2' for y in range(2011,2021)}, 2021:'SATQ21',
              2022:'SACUQ2', 2023:'SACUQ2', 2024:'SACUQ2', 2025:'SATQ1'}
QA_WEIGHTS = {y:('_LCPWTV1' if y==2022 else '_LCPWTV2' if y==2024 else '_LLCPWT') for y in YEARS}
OUTCOMES = ['current_smoker','quit_attempt','former_among_ever']
BY = ['race_eth','income','education','age_group','sex','freq_mental_distress']
GAPS = [('race_eth','Black, non-Hispanic','White, non-Hispanic'),
        ('race_eth','Hispanic','White, non-Hispanic'),
        ('income','<$25k','$75k+'),('education','Less than high school','College graduate'),
        ('freq_mental_distress','14+ days','0-13 days'),('sex','Male','Female'),
        ('age_group','45-54','18-24')]
KEEP = {'_STATE','_STSTR','_PSU','_LLCPWT','_LCPWTV1','_LCPWTV2','_REGION','CPCOUNTY','SEQNO',
        '_SMOKER3','_RFSMOK3','STOPSMK2','SMOKE100','SMOKDAY2','SATQ21','SACUQ2','SATQ1',
        '_AGE_G','_EDUCAG','INCOME2','INCOME3','_RACEGR2','_RACEGR3','_RACEGR4','SEX','SEX1',
        '_SEX','MENTHLTH','MENTCIGS','QSTVER','_LLCPM13'}

def load(root):
    frames=[]; checks=[]
    for year in YEARS:
        p=Path(root)/'data'/f'iadata{year%100:02d}_main.csv'
        d=pd.read_csv(p,encoding='latin1',usecols=lambda c:c in KEEP,
                      dtype={'CPCOUNTY':str},low_memory=False)
        assert d._STATE.eq(19).all(), f'Non-Iowa record in {year}'
        assert d._LLCPWT.gt(0).all() and d[['_STSTR','_PSU']].notna().all().all()
        assert not d.SEQNO.duplicated().any(), f'Duplicate respondent in {year}'
        d.insert(0,'year',year)
        w=d[QA_WEIGHTS[year]]; q=d[QA_SOURCES[year]]
        eligible=d._SMOKER3.isin([1,2]) & w.gt(0)
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        manifest=Path(__file__).with_name('input_manifest.json')
        if manifest.exists():
            expected=json.loads(manifest.read_text())['data_sha256'][str(year)]
            assert digest==expected, f'Input changed in {year}; audit the new release before rerunning'
        checks.append(dict(year=year,n=len(d),sha256=digest,
                           quit_source=QA_SOURCES[year],quit_weight=QA_WEIGHTS[year],
                           quit_eligible_smokers=int(eligible.sum()),quit_valid=int((eligible&q.isin([1,2])).sum()),
                           quit_response_fraction=float(q[eligible].isin([1,2]).mean()),
                           stop_smk_nonmissing=int(d.STOPSMK2.notna().sum()),
                           strata=int(d._STSTR.nunique()),psus=int(d._PSU.nunique())))
        frames.append(d)
    return pd.concat(frames,ignore_index=True),pd.DataFrame(checks)

def assign_county(raw):
    """Exact or explicit aliases; otherwise a unique high-similarity county-name candidate.

    Modal region is learned by year from exact county names. It checks coarse consistency,
    not individual county accuracy. Ambiguous aliases within a region are left unassigned.
    Fuzzy name threshold is .85, with >=.10 separation from the next county-name score.
    These cutoffs are explicit analyst choices and are examined using other crosswalks.
    """
    d=raw.copy(); tok=d.CPCOUNTY.map(_norm)
    exact=tok.map(COUNTY_KEYS)
    z=pd.DataFrame({'year':d.year,'fips':exact,'region':d._REGION}).dropna()
    reg=z.groupby(['year','fips']).region.agg(lambda s:s.value_counts().idxmax()).to_dict()
    cache={}; fips=[];methods=[];scores=[]
    miss=MISSING_TOKENS|{'nosabe','nose','777','999','888','77','99','88888','7777','9999'}
    for yr,t,r in zip(d.year,tok,d._REGION):
        key=(yr,t,r)
        if key not in cache:
            cand=[]; m='unresolved'; best=np.nan
            if t in miss: m='missing'
            elif t in COUNTY_KEYS or t in ALIASES:
                cand=list(dict.fromkeys(ALIASES.get(t,[])+([COUNTY_KEYS[t]] if t in COUNTY_KEYS else [])))
                m='exact' if t in COUNTY_KEYS else 'alias'
            elif t.isdigit():
                v=int(t)
                if v>999 and v//1000!=19: m='non_iowa_numeric'
                elif v%1000 in IOWA_COUNTIES: cand=[v%1000];m='numeric'
            elif len(t)>=4:
                ranked=sorted([(difflib.SequenceMatcher(None,t,k).ratio(),v) for k,v in COUNTY_KEYS.items()],reverse=True)
                best=ranked[0][0]
                if best>=.85 and best-ranked[1][0]>=.10:
                    cand=[ranked[0][1]];m='fuzzy_unique'
            ok=[c for c in cand if reg.get((yr,c))==r]
            chosen=ok[0] if len(ok)==1 else np.nan
            if cand and len(ok)!=1: m+='_'+('ambiguous' if len(ok)>1 else 'region_mismatch')
            cache[key]=(chosen,m,best)
        c,m,s=cache[key];fips.append(c);methods.append(m);scores.append(s)
    d['county_text_norm']=tok;d['county_fips']=pd.array(fips,dtype='Int64')
    d['county_method']=methods;d['county_match_score']=scores
    d['county_name']=d.county_fips.map(IOWA_COUNTIES)
    return geography(d)

def geography(d,nearby=NEARBY,metro=OTHER_METRO):
    d=d.copy(); f=d.county_fips
    d['geo']=np.select([f.eq(153).fillna(False).to_numpy(bool),f.isin(nearby),f.isin(metro)],
                        GEO[:3],default='Other Iowa counties')
    d.loc[f.isna(),'geo']='County unknown'
    return d

def first(d,cols):
    x=pd.Series(np.nan,index=d.index)
    for c in cols:
        if c in d:x=x.fillna(d[c])
    return x

def harmonize(d):
    d=d.copy();s=d._SMOKER3
    d['current_smoker']=s.map({1:1.,2:1.,3:0.,4:0.})
    d['former_among_ever']=s.map({1:0.,2:0.,3:1.})
    d['quit_attempt']=np.nan;d['w_quit']=np.nan
    for year in YEARS:
        ix=d.year.eq(year);q=d.loc[ix,QA_SOURCES[year]]
        d.loc[ix,'quit_attempt']=q.map({1:1.,2:0.}).where(d.loc[ix,'current_smoker'].eq(1))
        d.loc[ix,'w_quit']=d.loc[ix,QA_WEIGHTS[year]]
    d['age_g']=d._AGE_G
    d['age_group']=d._AGE_G.map({1:'18-24',2:'25-34',3:'35-44',4:'45-54',5:'55-64',6:'65+'})
    d['sex']=first(d,['_SEX','SEX1','SEX']).map({1:'Male',2:'Female'})
    d['race_eth']=first(d,['_RACEGR4','_RACEGR3','_RACEGR2']).map({1:'White, non-Hispanic',2:'Black, non-Hispanic',
                       3:'Other/multiracial, non-Hispanic',4:'Other/multiracial, non-Hispanic',5:'Hispanic'})
    inc=first(d,['INCOME3','INCOME2'])
    d['income']=inc.map({1:'<$25k',2:'<$25k',3:'<$25k',4:'<$25k',5:'$25k-<50k',6:'$25k-<50k',
                         7:'$50k-<75k',8:'$75k+',9:'$75k+',10:'$75k+',11:'$75k+'}).fillna('Not reported')
    d['education']=d._EDUCAG.map({1:'Less than high school',2:'High school graduate',3:'Some college',4:'College graduate'})
    mh=d.MENTHLTH
    d['freq_mental_distress']=np.select([mh.between(14,30),mh.between(1,13)|mh.eq(88)],
                                      ['14+ days','0-13 days'],default=None)
    return d

def design(d,outcome,years=None):
    """For a split form select its full eligible sample, not only the smokers/respondents."""
    if years is not None:d=d[d.year.isin(years)]
    d=d.copy();w='w_quit' if outcome=='quit_attempt' else '_LLCPWT'
    d=d[d[w].gt(0)].copy();d['w']=d[w]/d.year.nunique()
    # Collision-free nested keys retain independent annual samples.
    d['h']=list(zip(d.year.astype(int),d._STSTR.astype(int)))
    d['c']=list(zip(d.year.astype(int),d._PSU.astype(int)))
    prepare_design(d)
    return d

def prepare_design(d):
    # Each released Iowa PSU identifies one respondent; keep the generic fallback below
    # for datasets where a PSU includes multiple respondents.
    hc,_=pd.factorize(d.h);nh=np.bincount(hc)
    d.attrs['fast_design']=(len(d),hc,nh,d.c.nunique()==len(d))
    d.attrs['critical']=(stats.t.ppf(.975,max(1,d.c.nunique()-len(nh))),max(1,d.c.nunique()-len(nh)))

def variance(d,score,singleton='centered'):
    a=np.asarray(score,float);scalar=a.ndim==1
    if scalar:a=a[:,None]
    cached=d.attrs.get('fast_design')
    if cached is None or cached[0]!=len(d):prepare_design(d);cached=d.attrs['fast_design']
    _,hc,nh,unique=cached
    if unique:
        totals=np.column_stack([np.bincount(hc,weights=a[:,j],minlength=len(nh)) for j in range(a.shape[1])])
        n=nh[hc];dev=a-totals[hc]/n[:,None];ix=n>1
        v=(dev[ix]*(n[ix]/(n[ix]-1))[:,None]).T@dev[ix]
        if (n==1).any() and singleton=='centered':
            u=a[n==1]-a.mean(axis=0);v+=u.T@u
        elif singleton not in ['centered','certainty']:raise ValueError(singleton)
        return float(v[0,0]) if scalar else v
    z=pd.DataFrame(a,index=d.index);z['h']=d.h;z['c']=d.c
    t=z.groupby(['h','c'],sort=False).sum();g=t.groupby(level=0)
    n=g[t.columns[0]].transform('size').to_numpy();dev=t.to_numpy()-g.transform('mean').to_numpy()
    ix=n>1;v=(dev[ix]*(n[ix]/(n[ix]-1))[:,None]).T@dev[ix]
    if (n==1).any() and singleton=='centered':
        # Grand-mean centering instead of silently treating lone PSUs as certainty units.
        u=t.to_numpy()[n==1]-t.to_numpy().mean(axis=0)
        v+=u.T@u
    elif singleton not in ['centered','certainty']:raise ValueError(singleton)
    return float(v[0,0]) if scalar else v

def critical(d):
    c=d.attrs.get('fast_design')
    if c is None or c[0]!=len(d):prepare_design(d)
    return d.attrs['critical']

def proportion(d,y,mask=None,return_scores=False,adjust=False,singleton='centered'):
    m=np.ones(len(d),bool) if mask is None else np.asarray(mask,bool)
    yy=d[y].to_numpy(float);valid=m&np.isfinite(yy)
    w=d.w.to_numpy()*valid;W=w.sum();n=int(valid.sum())
    if W<=0:
        r=dict(est=np.nan,se=np.nan,lo=np.nan,hi=np.nan,n=0,events=0,neff=0.,rse=np.nan,
               flag=True,unweighted=np.nan,wsum=0.,df=critical(d)[1]);sc=np.zeros(len(d))
        return (r,sc) if return_scores else r
    est=float(np.nansum(w*yy)/W);sc=w*(np.nan_to_num(yy)-est)/W
    if adjust:
        est=0.;sc=np.zeros(len(d))
        for age,s in STD_POP_2000.items():
            rr,ss=proportion(d,y,m&d.age_g.eq(age).to_numpy(),True,singleton=singleton)
            if rr['n']==0:
                r=dict(est=np.nan,se=np.nan,lo=np.nan,hi=np.nan,n=n,events=int(np.nansum(yy[valid])),
                       neff=W**2/(w@w),rse=np.nan,flag=True,unweighted=float(np.nanmean(yy[valid])),wsum=W,df=critical(d)[1])
                return (r,sc) if return_scores else r
            est+=s*rr['est'];sc+=s*ss
    se=np.sqrt(max(0,variance(d,sc,singleton)));t,df=critical(d)
    if 0<est<1:
        logit=np.log(est/(1-est));slogit=se/(est*(1-est))
        lo,hi=stats.logistic.cdf([logit-t*slogit,logit+t*slogit])
    else:lo,hi=np.nan,np.nan  # boundary cells require other interval methods
    rse=se/est if est>0 else np.inf;neff=W**2/(w@w)
    r=dict(est=est,se=float(se),lo=float(lo),hi=float(hi),n=n,events=int(np.nansum(yy[valid])),
           neff=float(neff),rse=float(rse),flag=bool(n<50 or neff<50 or rse>.30 or est in [0,1]),
           unweighted=float(np.nanmean(yy[valid])),wsum=float(W),df=df)
    return (r,sc) if return_scores else r

def masks(d):
    return {**{g:d.geo.eq(g).to_numpy() for g in GEO[:3]},'Iowa overall':np.ones(len(d),bool)}

def difference(d,y,a,b,adjust=False):
    ra,za=proportion(d,y,a,True,adjust);rb,zb=proportion(d,y,b,True,adjust)
    diff=ra['est']-rb['est'];se=np.sqrt(variance(d,za-zb));t,df=critical(d)
    return dict(est_a=ra['est'],est_b=rb['est'],diff=diff,se=se,lo=diff-t*se,hi=diff+t*se,
                p=2*stats.t.sf(abs(diff/se),df) if se>0 else np.nan,n_a=ra['n'],n_b=rb['n'],
                flag=ra['flag'] or rb['flag'],ratio=ra['est']/rb['est'] if rb['est']>0 else np.nan)

def regress(d,y,mask,X):
    xx=np.column_stack([np.ones(len(d)),np.asarray(X,float)]);yy=d[y].to_numpy(float)
    valid=np.asarray(mask,bool)&np.isfinite(yy)&np.isfinite(xx).all(axis=1)
    ww=d.w.to_numpy()*valid;yy=np.nan_to_num(yy)
    A=xx.T@(ww[:,None]*xx);ai=np.linalg.inv(A);beta=ai@(xx.T@(ww*yy))
    sc=xx*(ww*(yy-xx@beta))[:,None];v=ai@variance(d,sc)@ai
    se=np.sqrt(np.diag(v));t,df=critical(d)
    return pd.DataFrame({'coef':beta,'se':se,'lo':beta-t*se,'hi':beta+t*se,
                         'p':2*stats.t.sf(abs(beta/se),df)})

def bh(p):
    a=np.asarray(p,float);out=np.full(len(a),np.nan);ix=np.flatnonzero(np.isfinite(a));order=ix[np.argsort(a[ix])]
    out[order]=np.minimum(1,np.minimum.accumulate((a[order]*len(order)/np.arange(1,len(order)+1))[::-1])[::-1])
    return out

def run(root,out):
    root=Path(root);out=Path(out);td=out/'tables';fd=out/'figures'
    td.mkdir(parents=True,exist_ok=True);fd.mkdir(parents=True,exist_ok=True)
    def save(x,name):x.to_csv(td/(name+'.csv'),index=False);return x
    raw,checks=load(root);d=harmonize(assign_county(raw));save(checks,'source_inventory')
    cross=d.groupby(['year','county_text_norm','_REGION','county_method','county_name'],dropna=False).size().rename('n').reset_index()
    save(cross,'county_crosswalk')
    counts=d.groupby(['year','geo']).size().rename('n').reset_index();save(counts,'geography_sample_sizes')
    miss=[]
    for yr,x in d.groupby('year'):
        miss.append(dict(year=yr,county_unknown_n=int(x.county_fips.isna().sum()),
                         county_unknown_pct=100*x.county_fips.isna().mean(),
                         county_unknown_weighted_pct=100*x.loc[x.county_fips.isna(),'_LLCPWT'].sum()/x._LLCPWT.sum(),
                         smoking_missing_pct=100*x.current_smoker.isna().mean(),
                         income_unreported_pct=100*x.income.eq('Not reported').mean()))
    save(pd.DataFrame(miss),'missingness')
    designs={y:design(d,y) for y in OUTCOMES}
    rows=[]
    for y in OUTCOMES:
        for yr in YEARS:
            x=design(d,y,[yr])
            for geo,m in masks(x).items():rows.append(dict(outcome=y,year=yr,geo=geo,**proportion(x,y,m)))
    annual=save(pd.DataFrame(rows),'annual_estimates')
    rows=[];population=[]
    for lab,yrs in PERIODS.items():
        for y in OUTCOMES:
            x=design(d,y,yrs)
            for geo,m in masks(x).items():
                rows.append(dict(outcome=y,period=lab,geo=geo,adjusted=False,**proportion(x,y,m)))
                if y=='current_smoker':rows.append(dict(outcome=y,period=lab,geo=geo,adjusted=True,**proportion(x,y,m,adjust=True)))
                if y=='current_smoker':
                    for by in BY:
                        for level in sorted(d[by].dropna().unique()):
                            # Includes explicit income nonresponse; other missing categories are reported separately.
                            xx=x.copy();xx['indicator']=np.where(xx[by].notna(),xx[by].eq(level).astype(float),np.nan)
                            population.append(dict(period=lab,geo=geo,variable=by,level=level,**proportion(xx,'indicator',m)))
    periods=save(pd.DataFrame(rows),'period_estimates');save(pd.DataFrame(population),'study_population')
    rows=[]
    for y in OUTCOMES:
        for lab,yrs in PERIODS.items():
            x=design(d,y,yrs);base=x.geo.eq('Polk County').to_numpy()
            for by in BY:
                for lev in sorted(d[by].dropna().unique()):
                    m=base&x[by].eq(lev).to_numpy()
                    rows.append(dict(outcome=y,period=lab,variable=by,level=lev,adjusted=False,**proportion(x,y,m)))
                    if y=='current_smoker' and by!='age_group':
                        rows.append(dict(outcome=y,period=lab,variable=by,level=lev,adjusted=True,**proportion(x,y,m,adjust=True)))
    sub=save(pd.DataFrame(rows),'polk_subgroups')
    rows=[]
    for y in OUTCOMES:
        x=designs[y];yc=x.year.to_numpy()-2011
        for geo,m in masks(x).items():
            r=regress(x,y,m,yc[:,None]).iloc[1]
            rows.append(dict(outcome=y,comparison=geo,kind='slope',estimate_pp=100*r.coef,lo=100*r.lo,hi=100*r.hi,p=r.p))
        a=x.geo.eq('Polk County').to_numpy()
        for geo,b in [('Known other Iowa counties',x.county_fips.notna().to_numpy()&~a),
                      ('All nonassigned-to-Polk respondents',~a),
                      *[(g,x.geo.eq(g).to_numpy()) for g in GEO[1:3]]]:
            r=regress(x,y,a|b,np.column_stack([yc,a,a*yc])).iloc[3]
            rows.append(dict(outcome=y,comparison=geo,kind='Polk slope minus comparator',estimate_pp=100*r.coef,lo=100*r.lo,hi=100*r.hi,p=r.p))
    trends=save(pd.DataFrame(rows),'trend_tests')
    rows=[]
    for y in OUTCOMES:
        for lab,yrs in PERIODS.items():
            x=design(d,y,yrs);a=x.geo.eq('Polk County').to_numpy()
            # Unknown counties remain in statewide overall, but are not a clean rest-of-Iowa comparator.
            for geo,b in [('Known other Iowa counties',x.county_fips.notna().to_numpy()&~a),
                          ('All nonassigned-to-Polk respondents',~a),
                          *[(g,x.geo.eq(g).to_numpy()) for g in GEO[1:3]]]:
                rows.append(dict(outcome=y,period=lab,comparison=geo,**difference(x,y,a,b)))
    save(pd.DataFrame(rows),'geography_contrasts')
    rows=[]
    for y in OUTCOMES:
        for by,a,b in GAPS:
            ds=[]
            for plab in ['2011-2015','2021-2025']:
                x=design(d,y,PERIODS[plab]);m=x.geo.eq('Polk County').to_numpy()
                ds.append(difference(x,y,m&x[by].eq(a).to_numpy(),m&x[by].eq(b).to_numpy()))
            u,v=ds;dd=v['diff']-u['diff'];se=np.hypot(u['se'],v['se']);p=2*stats.norm.sf(abs(dd/se))
            rows.append(dict(outcome=y,variable=by,group=a,reference=b,gap_early=u['diff'],gap_recent=v['diff'],
                             recent_lo=v['lo'],recent_hi=v['hi'],recent_p=v['p'],ratio_early=u['ratio'],ratio_recent=v['ratio'],
                             change=dd,se=se,lo=dd-1.96*se,hi=dd+1.96*se,p=p,
                             n_early=u['n_a'],n_recent=v['n_a'],flag=u['flag'] or v['flag']))
    gaps=pd.DataFrame(rows);gaps['q_all21']=bh(gaps.p)
    gaps['q_within_outcome']=gaps.groupby('outcome').p.transform(lambda s:bh(s))
    gaps['recent_q_within_outcome']=gaps.groupby('outcome').recent_p.transform(lambda s:bh(s))
    save(gaps,'disparity_gap_changes')
    changes=[]
    for y in OUTCOMES:
        for by in BY:
            for lev in sorted(d[by].dropna().unique()):
                rr=[]
                for lab in ['2011-2015','2021-2025']:
                    xx=design(d,y,PERIODS[lab]);mm=xx.geo.eq('Polk County').to_numpy()&xx[by].eq(lev).to_numpy()
                    rr.append(proportion(xx,y,mm))
                aa,bb=rr;delta=bb['est']-aa['est'];se=np.hypot(aa['se'],bb['se'])
                changes.append(dict(outcome=y,variable=by,level=lev,early=aa['est'],recent=bb['est'],change=delta,
                                    lo=delta-1.96*se,hi=delta+1.96*se,p=2*stats.norm.sf(abs(delta/se)) if se>0 else np.nan,
                                    n_early=aa['n'],n_recent=bb['n'],flag=aa['flag'] or bb['flag']))
    save(pd.DataFrame(changes),'subgroup_changes')
    rows=[]
    for y in OUTCOMES:
        for geo in GEO:
            x=design(d,y,[2011,2012,2013]);a=proportion(x,y,masks(x)[geo]);x2=design(d,y,[2023,2024,2025]);b=proportion(x2,y,masks(x2)[geo])
            diff=b['est']-a['est'];se=np.hypot(a['se'],b['se'])
            rows.append(dict(outcome=y,geo=geo,early=a['est'],recent=b['est'],diff=diff,se=se,
                             lo=diff-1.96*se,hi=diff+1.96*se,p=2*stats.norm.sf(abs(diff/se)),n_early=a['n'],n_recent=b['n']))
    save(pd.DataFrame(rows),'endpoint_changes')
    profile=[];x=design(d,'current_smoker',PERIODS['2021-2025']);pm=x.geo.eq('Polk County').to_numpy()
    for by in BY:
        xx=x.copy();xx['one']=1.
        for lev in sorted(d[by].dropna().unique()):
            # Shares among all Polk smokers; unknown covariates are not redistributed.
            xx['group_indicator']=xx[by].eq(lev).astype(float)
            r=proportion(xx,'group_indicator',pm&xx.current_smoker.eq(1).to_numpy())
            profile.append(dict(variable=by,level=lev,share_smokers=r['est'],share_lo=r['lo'],share_hi=r['hi'],
                                weighted_smokers=float(xx.loc[pm&xx[by].eq(lev).to_numpy()&xx.current_smoker.eq(1).to_numpy(),'w'].sum())))
    save(pd.DataFrame(profile),'polk_smoker_profile')
    # County assignment sensitivities including the original crosswalk and county raking group proxy.
    sys.path.insert(0,str(root/'test_v1'));import brfss_polk as old
    legacy=harmonize(old.assign_county(raw));legacy=geography(legacy)
    exact=d.copy();exact.loc[~exact.county_method.eq('exact'),'county_fips']=pd.NA;exact=geography(exact)
    narrow=geography(d,NEARBY_NARROW,OTHER_METRO_NARROW)
    margin=legacy.copy();margin_rows=[]
    for yr,g in margin[margin.year>=2013].groupby('year'):
        code=int(g.loc[g.county_fips.eq(153),'_LLCPM13'].mode().iloc[0])
        proxy=g._LLCPM13.eq(code)
        known=g.county_fips.notna();agree=float(proxy[known].eq(g.loc[known,'county_fips'].eq(153)).mean())
        margin_rows.append(dict(year=yr,polk_margin_code=code,n_margin=int(proxy.sum()),agreement_with_assigned=agree))
        margin.loc[g.index,'geo']=np.where(proxy,'Polk County','Other Iowa counties')
    save(pd.DataFrame(margin_rows),'county_margin_proxy_audit')
    sens=[]
    for label,dd in [('Conservative primary',d),('Original crosswalk',legacy),('Exact names only',exact),('Original request lists',narrow)]:
        for y in OUTCOMES:
            for lab,yrs in PERIODS.items():
                xx=design(dd,y,yrs)
                for geo,m in masks(xx).items():sens.append(dict(analysis=label,outcome=y,period=lab,geo=geo,**proportion(xx,y,m)))
    for lab,yrs in [('2013-2015',[2013,2014,2015]),('2021-2025',PERIODS['2021-2025'])]:
        for y in OUTCOMES:
            for label,dd in [('County raking proxy',margin),('Original text same years',legacy)]:
                xx=design(dd,y,yrs);sens.append(dict(analysis=label,outcome=y,period=lab,geo='Polk County',**proportion(xx,y,xx.geo.eq('Polk County').to_numpy())))
    save(pd.DataFrame(sens),'sensitivity_estimates')
    ws=[]
    for yr in [2022,2024]:
        xx=design(d,'quit_attempt',[yr]);naive=xx.copy();naive['w']=naive._LLCPWT
        for geo,m in masks(xx).items():
            rr=proportion(xx,'quit_attempt',m);ss=proportion(naive,'quit_attempt',m)
            ws.append(dict(year=yr,geo=geo,correct_weight=QA_WEIGHTS[yr],correct_est=rr['est'],
                           naive_llcpwt_est=ss['est'],difference_pp=100*(rr['est']-ss['est'])))
    save(pd.DataFrame(ws),'quit_weight_sensitivity')
    bounds=[]
    for lab,yrs in {**{str(yr):[yr] for yr in YEARS},**PERIODS}.items():
        xx=design(d,'quit_attempt',yrs)
        for geo,m in masks(xx).items():
            current=np.asarray(m)&xx.current_smoker.eq(1).to_numpy()
            w=xx.w.to_numpy();den=w[current].sum();yes=(current&xx.quit_attempt.eq(1).to_numpy())
            missing=current&xx.quit_attempt.isna().to_numpy()
            bounds.append(dict(period=lab,geo=geo,lower=w[yes].sum()/den,upper=(w[yes].sum()+w[missing].sum())/den,
                               weighted_missing_fraction=w[missing].sum()/den,n_current=int(current.sum())))
    save(pd.DataFrame(bounds),'quit_nonresponse_bounds')
    single=[]
    for y in OUTCOMES:
        for yr in YEARS:
            xx=design(d,y,[yr]);ss=xx.groupby('h').c.nunique();num=int(ss.eq(1).sum())
            if num:
                for geo,m in masks(xx).items():
                    a=proportion(xx,y,m);b=proportion(xx,y,m,singleton='certainty')
                    single.append(dict(outcome=y,year=yr,geo=geo,singleton_strata=num,se_centered=a['se'],se_certainty=b['se']))
    save(pd.DataFrame(single),'singleton_sensitivity')
    # Menthol is descriptive, statewide only, and requires clear small-sample flags.
    xx=design(d,'current_smoker',[2023]);xx['menthol']=xx.MENTCIGS.map({1:1.,2:0.}).where(xx.current_smoker.eq(1))
    ment=[]
    for lev in ['White, non-Hispanic','Black, non-Hispanic','Hispanic']:
        ment.append(dict(race_eth=lev,**proportion(xx,'menthol',xx.race_eth.eq(lev).to_numpy())))
    save(pd.DataFrame(ment),'menthol_context_2023')
    evidence=[]
    try:
        import fitz
        for p in sorted((root/'questions').glob('*.pdf')):
            yr=int(p.name[:4]);doc=fitz.open(p)
            for i,page in enumerate(doc):
                txt=page.get_text()
                if QA_SOURCES[yr] in txt or ('stopped smoking' in txt.lower() and 'trying to quit' in txt.lower()):
                    evidence.append(dict(year=yr,path=str(p.relative_to(root)),pdf_page=i+1,source_variable=QA_SOURCES[yr],
                                         source_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        save(pd.DataFrame(evidence),'questionnaire_evidence')
    except ImportError:pass
    plot(annual,sub,gaps,fd)
    checks_run=validate(d,raw,td)
    meta=dict(source_commit=SOURCE_COMMIT,n=len(d),county_assigned=int(d.county_fips.notna().sum()),
              county_assigned_pct=100*d.county_fips.notna().mean(),n_polk=int(d.county_fips.eq(153).sum()),
              python=sys.version,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,
              county_threshold=.85,county_margin=.10,independent_checks=checks_run)
    (out/'run_metadata.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps(meta,indent=2));return d

def validate(d,raw,td):
    """Independent package comparisons and structural checks; failures stop the run."""
    from samplics.estimation import TaylorEstimator
    from samplics.utils.types import PopParam
    rows=[]
    for yr,y in [(2011,'current_smoker'),(2019,'quit_attempt'),(2022,'quit_attempt'),(2024,'quit_attempt'),(2025,'quit_attempt')]:
        x=design(d,y,[yr]);m=x.geo.eq('Polk County').to_numpy();r=proportion(x,y,m,singleton='certainty')
        ee=TaylorEstimator(PopParam.mean)
        # samplics removes singleton strata by default; explicitly compare after removing
        # lone strata for this independent check so no unsupported certainty claim is made.
        nn=x.groupby('h').c.transform('size');x=x[nn>1].copy();m=x.geo.eq('Polk County').to_numpy()
        r=proportion(x,y,m,singleton='certainty')
        h=pd.factorize(x.h)[0];c=pd.factorize(x.c)[0]
        ee.estimate(y=x[y].fillna(0).to_numpy(),samp_weight=x.w.to_numpy(),stratum=h,psu=c,
                    domain=np.where(m&x[y].notna().to_numpy(),'Polk','Other'),remove_nan=False)
        delta=max(abs(r['est']-ee.point_est['Polk']),abs(r['se']-ee.stderror['Polk']))
        assert delta<1e-10,(yr,y,delta)
        rows.append(dict(year=yr,outcome=y,estimate=r['est'],se=r['se'],independent_estimate=ee.point_est['Polk'],
                         independent_se=ee.stderror['Polk'],max_absolute_difference=delta,check='PASS'))
    assert len(d)==124819 and raw._STATE.eq(19).all()
    assert d.loc[d.year>=2021,'quit_attempt'].notna().any()
    # Classification of smoking agrees with the independent CDC risk indicator.
    r=d._RFSMOK3.map({1:0.,2:1.});ok=r.notna()&d.current_smoker.notna()
    assert d.loc[ok,'current_smoker'].eq(r[ok]).all()
    for yr in [2022,2024]:
        ix=d.year.eq(yr)&d.quit_attempt.notna();assert d.loc[ix,'w_quit'].gt(0).all()
    x=design(d,'current_smoker',[2025]);m=x.geo.eq('Polk County').to_numpy()
    a=proportion(x,'current_smoker',m);b=x.loc[m&x.current_smoker.notna()]
    assert abs(a['est']-np.average(b.current_smoker,weights=b.w))<1e-12
    xx=x.copy();xx['w']*=7.;bb=proportion(xx,'current_smoker',m)
    assert abs(a['est']-bb['est'])<1e-12 and abs(a['se']-bb['se'])<1e-12
    # An independently aggregated WLS fit must equal the person-level WLS slope.
    x=design(d,'current_smoker');m=x.geo.eq('Polk County').to_numpy()
    reg=regress(x,'current_smoker',m,(x.year.to_numpy()-2011)[:,None])
    aa=pd.DataFrame([dict(year=yr,**proportion(design(d,'current_smoker',[yr]),'current_smoker',
                      design(d,'current_smoker',[yr]).geo.eq('Polk County').to_numpy())) for yr in YEARS])
    aggregated=np.polyfit(aa.year-2011,aa.est,1,w=np.sqrt(aa.wsum))[0]
    assert abs(aggregated-reg.iloc[1].coef)<1e-10
    pd.DataFrame(rows).to_csv(Path(td)/'independent_validation.csv',index=False)
    return {'package_comparisons':len(rows),'structural_checks':'PASS','weight_scale_invariance':'PASS',
            'aggregated_wls_crosscheck':'PASS',
            'smoking_indicator_agreement_n':int(ok.sum())}

def plot(annual,sub,gaps,folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'savefig.dpi':220,'svg.fonttype':'none'})
    colors=['#176B95','#C77C31','#746A93','#59666E']
    labels={'current_smoker':('Current cigarette smoking','Percent of adults'),
            'quit_attempt':('Past year cigarette quit attempts','Percent of current smokers'),
            'former_among_ever':('Former smoker share','Percent of ever smokers')}
    for y,(title,ylab) in labels.items():
        fig,ax=plt.subplots(figsize=(9.2,4.5))
        for geo,col in zip(GEO,colors):
            x=annual[(annual.outcome==y)&annual.geo.eq(geo)]
            ax.plot(x.year,100*x.est,'o-',color=col,ms=3,lw=1.7,label=geo)
            ax.fill_between(x.year,100*x.lo,100*x.hi,color=col,alpha=.09)
            fl=x[x.flag];ax.scatter(fl.year,100*fl.est,facecolor='white',edgecolor=col,zorder=4,s=30)
        ax.set(title=title,xlabel='Survey year',ylabel=ylab,xticks=range(2011,2026,2));ax.grid(axis='y',alpha=.18)
        ax.legend(fontsize=8.5,ncol=2,loc='upper right' if y=='current_smoker' else 'best')
        fig.text(.10,.01,'95% logit intervals. Hollow points: n or Kish effective n < 50, or RSE > 30%. Reconstructed counties.',fontsize=7.5,color='#59666E')
        fig.tight_layout(rect=[0,.04,1,1])
        for ext in ['png','svg','pdf']:fig.savefig(Path(folder)/(y+'_trends.'+ext))
        plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11.5,5.1),gridspec_kw={'width_ratios':[1.25,1,1.25]})
    for ax,by in zip(axes,['race_eth','income','education']):
        levels=sorted(sub.loc[sub.variable.eq(by),'level'].unique())
        for j,(lab,col) in enumerate([('2011-2015','#9EAEB8'),('2021-2025','#176B95')]):
            x=sub[(sub.outcome=='current_smoker')&sub.variable.eq(by)&sub.period.eq(lab)&~sub.adjusted].set_index('level').reindex(levels)
            yy=np.arange(len(levels))+(j-.5)*.22
            ax.errorbar(x.est*100,yy,xerr=np.array([x.est-x.lo,x.hi-x.est])*100,fmt='o',color=col,label=lab,capsize=2,ms=4)
        short=[s.replace(', non-Hispanic',' NH').replace('Other/multiracial NH','Other NH').replace('Less than high school','< High school').replace('High school graduate','High school').replace('College graduate','College') for s in levels]
        ax.set(yticks=np.arange(len(levels)),yticklabels=short,xlabel='Current smoking (%)',title=by.replace('_',' ').title(),xlim=(0,55))
        ax.invert_yaxis();ax.grid(axis='x',alpha=.18)
    axes[0].legend(fontsize=8,loc='lower right');fig.suptitle('Polk County smoking disparities',fontweight='bold')
    fig.tight_layout(rect=[0,.02,1,.95])
    for ext in ['png','svg','pdf']:fig.savefig(Path(folder)/('polk_disparities.'+ext))
    plt.close(fig)

if __name__=='__main__':
    base=Path(__file__).resolve().parents[1]
    run(base,Path(__file__).resolve().parent/'outputs')
