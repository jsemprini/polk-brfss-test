"""Reproduce the submitted v5 statistics with only input/output path adapters."""
from pathlib import Path
import sys,json,zipfile
sys.dont_write_bytecode=True
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(__file__).resolve().parent

def reproduce():
    nb=json.loads((ROOT/'test_v5/polk_brfss_analysis_v5.ipynb').read_text())
    ns={'__name__':'v5_reproduction','display':lambda *args:None}
    for i,c in enumerate(nb['cells']):
        if c['cell_type']!='code':continue
        source=''.join(c['source'])
        if 'HERE = next(p for p in CANDIDATES if is_v5(p))' in source:
            source=f'''import os,sys,subprocess
from pathlib import Path
ROOT=Path({str(ROOT)!r})
HERE=ROOT/'test_v5'
DATA_DIR=ROOT/'data'
OUT=Path({str(BASE/'work/v5_rerun')!r})
(OUT/'tables').mkdir(parents=True,exist_ok=True)
(OUT/'figures').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(HERE))
'''
        exec(compile(source,f'v5_cell_{i}','exec'),ns)
        if 'import brfss_polk as bp' in source:
            ns['bp'].NCI_REFERENCE='nci_sae_county_2021_2023.csv'
        print('PASS original cell',i,flush=True)
    records=[]
    with zipfile.ZipFile(ROOT/'test_v5/tables.zip') as z:
        for name in sorted(n for n in z.namelist() if n.endswith('.csv')):
            a=pd.read_csv(z.open(name));b=pd.read_csv(BASE/'work/v5_rerun/tables'/Path(name).name)
            pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-10,atol=1e-12)
            records.append({'table':Path(name).name,'rows':len(a),'status':'PASS'})
    pd.DataFrame(records).to_csv(BASE/'outputs/tables/v5_reproduction.csv',index=False)
    ns['df'].to_pickle(BASE/'work/v5_harmonized.pkl');ns['dq'].to_pickle(BASE/'work/v5_quit.pkl')
    print('PASS reproduced',len(records),'v5 tables')
    return ns

if __name__=='__main__':reproduce()
