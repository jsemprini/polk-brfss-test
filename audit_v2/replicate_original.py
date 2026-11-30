"""Execute the original notebook code with only filesystem setup adapted, then compare all tables."""
from pathlib import Path
import json
import zipfile
import tempfile
import pandas as pd
import numpy as np

def replicate(root,out):
    root=Path(root).resolve();out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    # The original notebooks contain ordinary Python; expressions need not be displayed
    # to reproduce their CSV tables. The statistical code is unchanged.
    nb=json.loads((root/'test_v1/polk_brfss_analysis.ipynb').read_text())
    import matplotlib
    matplotlib.use('Agg')
    from IPython.display import display
    ns={'__name__':'original_replication','display':display}
    for i,cell in enumerate(nb['cells']):
        if cell['cell_type']!='code':continue
        if i==2:
            source=f'''import os,sys,subprocess
from pathlib import Path
ROOT=Path({str(root)!r})
DATA_DIR=ROOT/'data'
OUT=Path({str(out)!r})
(OUT/'tables').mkdir(parents=True,exist_ok=True)
(OUT/'figures').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'test_v1'))
'''
        else:source=''.join(cell['source'])
        exec(compile(source,f'original_notebook_cell_{i}','exec'),ns)
    rows=[]
    with zipfile.ZipFile(root/'test_v1/test1-results.zip') as z:
        for path in sorted(n for n in z.namelist() if n.startswith('analysis/outputs/tables/') and n.endswith('.csv')):
            a=pd.read_csv(z.open(path));b=pd.read_csv(out/'tables'/Path(path).name)
            pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-10,atol=1e-12)
            cols=a.select_dtypes(include='number').columns
            delta=float(np.nanmax(np.abs(a[cols].to_numpy()-b[cols].to_numpy()))) if len(cols) else 0.
            rows.append(dict(table=Path(path).name,rows=len(a),columns=len(a.columns),status='match',max_numeric_diff=delta))
    result=pd.DataFrame(rows)
    assert len(result)==17
    result.to_csv(root/'audit_v2/outputs/tables/original_replication_comparison.csv',index=False)
    print(f'PASS: {len(result)} original tables reproduced; maximum numeric difference {result.max_numeric_diff.max():.3g}')
    return result

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    replicate(root,root/'audit_v2/original_rerun')
