"""Independent survey score implementation retained from audit_v2 and checked against v3."""
import numpy as np
import pandas as pd
from scipy import stats
from brfss_v4 import STD_POP_2000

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

def difference(d,y,a,b,adjust=False):
    ra,za=proportion(d,y,a,True,adjust);rb,zb=proportion(d,y,b,True,adjust)
    diff=ra['est']-rb['est'];se=np.sqrt(variance(d,za-zb));t,df=critical(d)
    return dict(est_a=ra['est'],est_b=rb['est'],diff=diff,se=se,lo=diff-t*se,hi=diff+t*se,
                p=2*stats.t.sf(abs(diff/se),df) if se>0 else np.nan,n_a=ra['n'],n_b=rb['n'],
                flag=ra['flag'] or rb['flag'],ratio=ra['est']/rb['est'] if rb['est']>0 else np.nan)

def bh(p):
    a=np.asarray(p,float);out=np.full(len(a),np.nan);ix=np.flatnonzero(np.isfinite(a));order=ix[np.argsort(a[ix])]
    out[order]=np.minimum(1,np.minimum.accumulate((a[order]*len(order)/np.arange(1,len(order)+1))[::-1])[::-1])
    return out
