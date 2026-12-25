"""Render the saved dispatch results without rerunning extraction."""
import os
import json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
p=Path(__file__).resolve().parent
s=json.loads((p/'confirmation-summary.json').read_text())
rows=[]
for key,name in [('original','Original pages'),('single','Header + single scan image'),('strips','Header + four image strips')]:
 c=s['conditions'][key]
 rows.append([name]+[f"{c[r]['correct']}/{c[r]['n']}" for r in ['text_first','largest_first','union_first']])
render_table(['Input','Text first','Largest image first','Image union first'],rows,str(p/'storage-dispatch.png'),title='Same rendered page, different routing decision',footnote='Correct branch counts. Paired variants of 30 forms; original set: 90 pages. Image thresholds: 50%.',width=1050)
(p/'figure-data.json').write_text(json.dumps(rows,indent=2))
