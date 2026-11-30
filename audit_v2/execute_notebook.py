"""Execute every notebook cell locally with IPython, without opening a kernel socket.

This alternative is useful in a workspace whose socket policy prevents Jupyter kernels.
The notebook remains an ordinary Colab/Jupyter notebook. This does not simulate a Colab host.
"""
from pathlib import Path
import os
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

def execute(path):
    path=Path(path).resolve();os.chdir(path.parent)
    notebook=nbformat.read(path,as_version=4);shell=InteractiveShell.instance()
    count=0
    for i,cell in enumerate(notebook.cells):
        if cell.cell_type!='code':continue
        count+=1
        with capture_output(stdout=True,stderr=True,display=True) as captured:
            result=shell.run_cell(cell.source,store_history=True)
        outputs=[]
        if captured.stdout:outputs.append(nbformat.v4.new_output('stream',name='stdout',text=captured.stdout))
        if captured.stderr:outputs.append(nbformat.v4.new_output('stream',name='stderr',text=captured.stderr))
        for out in captured.outputs:
            outputs.append(nbformat.v4.new_output('display_data',data=out.data,metadata=out.metadata))
        cell.outputs=outputs;cell.execution_count=count
        error=result.error_before_exec or result.error_in_exec
        if error:raise RuntimeError(f'Notebook cell {i} failed') from error
        print(f'PASS cell {i}',flush=True)
    notebook.metadata['audit_execution']={'engine':'IPython in-process','code_cells_passed':count,
        'note':'Every code cell executed locally. A Colab-host session was not used.'}
    nbformat.validate(notebook);nbformat.write(notebook,path)
    print('PASS notebook',count,'code cells',path.stat().st_size,'bytes')

if __name__=='__main__':execute(Path(__file__).with_name('Polk_BRFSS_Audit_and_Corrected_Analysis.ipynb'))
