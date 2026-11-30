"""Reproduce test_v3 without modifying any earlier folder.

Only notebook cell 2 is adapted: explicit test_v3 input helper and an audit_v4 output
directory. All statistical cells remain unchanged. Paths are tested separately.
"""
from pathlib import Path
import json,zipfile,sys
sys.dont_write_bytecode=True
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE=Path(__file__).resolve().parent

def reproduce():
    import matplotlib
    matplotlib.use('Agg')
    from IPython.display import display
    nb=json.loads((ROOT/'test_v3/polk_brfss_analysis_v3.ipynb').read_text())
    ns={'__name__':'v3_reproduction','display':display}
    for i,cell in enumerate(nb['cells']):
        if cell['cell_type']!='code':continue
        if i==2:
            source=f'''import os,sys,subprocess
from pathlib import Path
ROOT=Path({str(ROOT)!r})
HERE=ROOT/'test_v3'
DATA_DIR=ROOT/'data'
OUT=Path({str(BASE/'work/v3_rerun')!r})
(OUT/'tables').mkdir(parents=True,exist_ok=True)
(OUT/'figures').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(HERE))
'''
        else:source=''.join(cell['source'])
        exec(compile(source,f'v3_cell_{i}','exec'),ns)
    results=[]
    with zipfile.ZipFile(ROOT/'test_v3/tables.zip') as z:
        for path in sorted(n for n in z.namelist() if n.endswith('.csv')):
            a=pd.read_csv(z.open(path));b=pd.read_csv(BASE/'work/v3_rerun/tables'/Path(path).name)
            pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-10,atol=1e-12)
            cols=a.select_dtypes('number').columns
            delta=float(np.nanmax(abs(a[cols].to_numpy()-b[cols].to_numpy()))) if len(cols) else 0
            results.append(dict(table=Path(path).name,rows=len(a),status='PASS',max_numeric_difference=delta))
    result=pd.DataFrame(results)
    out=BASE/'outputs/tables';out.mkdir(parents=True,exist_ok=True)
    result.to_csv(out/'v3_reproduction.csv',index=False)
    ns['df'].to_pickle(BASE/'work/v3_harmonized.pkl')
    ns['dq'].to_pickle(BASE/'work/v3_quit.pkl')
    print(result.to_string(index=False));print('PASS',len(result),'tables')
    return result

if __name__=='__main__':reproduce()
