"""Render saved diagnostic results and verify alignment with historical scores."""
import os
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
import csv,json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OUT=Path(__file__).resolve().parent
s=json.loads((OUT/'summary.json').read_text())
old={(r['id'],r['engine']):r for r in csv.DictReader((ROOT/'results/raw_metrics.csv').open())}
rows=list(csv.DictReader((OUT/'scan_metrics.csv').open()))
assert len(rows)==120
for r in rows: assert abs(float(r['nes'])-float(old[r['id'],r['engine']]['accuracy']))<1e-12
assert len(list(csv.DictReader((OUT/'classifier.csv').open())))==270
assert len(list(csv.DictReader((OUT/'ocr_disabled.csv').open())))==30
manifest=json.loads((ROOT/'results/manifest.json').read_text())
checks={'scan_scores_match_archive':True,'scan_metric_rows':120,'classifier_calls':270,'ocr_disabled_pages':30}
(OUT/'validation.json').write_text(json.dumps(checks,indent=2))
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
names={'pymupdf4llm':'PyMuPDF4LLM','docling':'Docling','tesseract':'Tesseract'}
def fmt(x):return f"{100*x['mean']:.2f} [{100*x['ci'][0]:.2f}, {100*x['ci'][1]:.2f}]"
table=[[name,fmt(s['scan_metrics'][e]['nes']),fmt(s['scan_metrics'][e]['f1'])] for e,name in names.items()]
(OUT/'scan-table.json').write_text(json.dumps({'headers':['Engine','Edit similarity (%)','Word-occurrence F1 (%)'],'rows':table},indent=2))
render_table(['Engine','Edit similarity (%)','Word-occurrence F1 (%)'],table,str(OUT/'scan-metrics.png'),title='Does the scan advantage survive ignoring word order?',subtitle='Same 30 scanned forms; mean and 95% paired page-bootstrap intervals',footnote='Saved extraction outputs rescored. F1 ignores word order and field placement.',highlight=[1])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,3.6),layout='constrained')
vals=[100,0];bounds=[s['stress']['original_wilson_ci'],s['stress']['modified_wilson_ci']]
ax.barh([1,0],vals,color=['#167d9a','#d16a3d'],height=.48)
for y,v,ci in zip([1,0],vals,bounds):
 ax.errorbar(v,y,xerr=[[max(0,v-100*ci[0])],[max(0,100*ci[1]-v)]],fmt='o',color='#222222',capsize=5)
ax.set_yticks([1,0],['Original image-only scans','Same scans + text header'])
ax.set_xlim(-3,108);ax.set_xlabel('Pages sent to the scan branch (%)')
ax.set_title('A text header defeats this scan-detection rule',loc='left',weight='bold',pad=16)
ax.text(50,1,'30 / 30',ha='center',va='center',color='white',weight='bold');ax.text(16,0,'0 / 30',va='center',weight='bold')
ax.spines[['top','right']].set_visible(False)
fig.text(.02,-.04,'Paired constructed stress test; 95% Wilson intervals. No extraction-quality score on modified pages.',fontsize=9)
fig.savefig(OUT/'header-stress.png',dpi=180,bbox_inches='tight');plt.close(fig)
print(json.dumps(checks))
