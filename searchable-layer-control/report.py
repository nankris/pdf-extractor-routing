"""Render the saved negative-control dispatch counts."""
import os
import json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
p=Path(__file__).resolve().parent
s=json.loads((p/'confirmation-unicode-summary.json').read_text())
rows=[]
for key,name in [('text_first','Text first'),('largest_first','Largest image first'),('union_first','Image union first')]:
 a=s['unnecessary_scan_dispatch'][key];lo,hi=a['wilson_ci']
 rows.append([name,f"{a['k']}/{a['n']}",f'{max(0,lo)*100:.2f}–{min(1,hi)*100:.2f}%'])
(p/'figure-data.json').write_text(json.dumps(dict(headers=['Rule','Unnecessary OCR dispatch','95% Wilson interval'],rows=rows),indent=2))
render_table(['Rule','Unnecessary OCR dispatch','95% Wilson interval'],rows,str(p/'searchable-layer-dispatch.png'),title='A complete text layer does not stop coverage rules',subtitle='30 constructed searchable scans; embedded-text F1: 100%',footnote='All extracted references match exactly; all renders are unchanged. OCR was not rerun.',width=1000)
