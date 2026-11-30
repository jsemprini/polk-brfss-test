"""Download the public data service used by NCI's smoking map; cache exact replies."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import json,hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
BASE=Path(__file__).resolve().parent
SERVICE='https://arcgisproxy01.imsweb.com/arcgis/rest/services/Public_SAE/BRFSS_RY2025/MapServer'
TABLES={'2011-2013':(8,205),'2014-2016':(5,206),'2017-2019':(4,207),'2021-2023':(6,213)}

def retrieve(refresh=False):
    ref=BASE/'reference';ref.mkdir(exist_ok=True)
    provenance=ref/'nci_provenance.json'
    previous={m['file']:m for m in json.loads(provenance.read_text())} if provenance.exists() else {}
    jobs=[(period,kind,ids[k]) for period,ids in TABLES.items() for k,kind in enumerate(['county','state'])]
    def one(job):
        period,kind,table=job
        prefix='tbl_' if kind=='state' else ''
        fields=([prefix+'STATE_NAME',prefix+'STATE_FIPS'] if kind=='state' else ['County_Name','FIPSN'])
        fields += [f'Current_{sex}_{suffix}' for sex in ['Both','Male','Female'] for suffix in ['EstPct','LowCI','HiCI']]
        params={'where':prefix+"STATE_AB='IA'",'outFields':','.join(fields),'returnGeometry':'false','f':'json'}
        url=f'{SERVICE}/{table}/query?'+urlencode(params)
        path=ref/f'nci_{kind}_{period}.json'
        downloaded=refresh or not path.exists()
        if downloaded:path.write_bytes(urlopen(url,timeout=45).read())
        b=path.read_bytes();j=json.loads(b)
        digest=hashlib.sha256(b).hexdigest()
        if not downloaded and path.name in previous:assert digest==previous[path.name]['sha256'],'Cached NCI response changed: '+path.name
        if 'error' in j:raise RuntimeError(j['error'])
        assert not j.get('exceededTransferLimit',False)
        assert len(j['features'])==(99 if kind=='county' else 1)
        rows=[]
        for feature in j['features']:
            a=feature['attributes']
            for sex in ['Both','Male','Female']:
                rows.append(dict(period=period,geography=kind,sex=sex,
                    fips=int(a['FIPSN'] if kind=='county' else a['tbl_STATE_FIPS'])* (1 if kind=='county' else 1000),
                    county=a['County_Name'] if kind=='county' else a['tbl_STATE_NAME'],
                    nci_pct=a[f'Current_{sex}_EstPct'],nci_lcl=a[f'Current_{sex}_LowCI'],nci_ucl=a[f'Current_{sex}_HiCI'],source=url))
        date=datetime.now(ZoneInfo('America/Chicago')).date().isoformat() if downloaded else previous.get(path.name,{}).get('retrieved','2026-11-30')
        return rows,dict(file=path.name,url=url,sha256=digest,retrieved=date)
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(one,jobs))
    data=pd.DataFrame([r for rows,_ in results for r in rows])
    assert not data.duplicated(['period','geography','sex','fips']).any()
    assert data.nci_pct.between(data.nci_lcl,data.nci_ucl).all()
    data.to_csv(ref/'nci_current_smoking_2011_2023.csv',index=False)
    (ref/'nci_provenance.json').write_text(json.dumps([m for _,m in results],indent=2)+'\n')
    print(data[data.fips.isin([19153,19000])].drop(columns='source').to_string(index=False))
    return data

if __name__=='__main__':retrieve()
