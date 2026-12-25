import os
import json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
p=Path(__file__).resolve().parent
s=json.loads((p/'confirm-summary.json').read_text())
def fmt(x):return f"{100*x['mean']:.2f}% [{100*x['ci'][0]:.2f}, {100*x['ci'][1]:.2f}]"
a=s['conditions']['header'];b=s['conditions']['original']
rows=[['Text-first: original pages',f"{b['text_first']['correct']}/90",'—'],['Text-first: scans with header',f"{a['text_first']['correct']}/30",fmt(a['content_f1'])],['Image-first: original pages',f"{b['image_first']['correct']}/90",'—'],['Image-first: scans with header',f"{a['image_first']['correct']}/30",'OCR output not measured']]
render_table(['Dispatch rule and input','Correct branch','Original-content F1'],rows,str(p/'dispatch-consequence.png'),title='A text header hides the need for OCR',footnote='30 paired forms; content F1 from actual embedded-text extraction. Image-first changes dispatch only.')
(p/'figure-data.json').write_text(json.dumps(rows,indent=2))
