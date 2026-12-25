"""Idealized searchable-scan negative control with construction gates."""
import os
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false')
import csv,hashlib,importlib.util,json,resource,sys,time
from pathlib import Path
import numpy as np
import pymupdf as fitz
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mixed-content-controls'))
from run import f1,wilson,normalize_text
spec=importlib.util.spec_from_file_location('storage',ROOT/'image-storage-ablation/run.py');storage=importlib.util.module_from_spec(spec);spec.loader.exec_module(storage)
OUT=Path(__file__).resolve().parent

def main():
 start=time.perf_counter();label='pilot-unicode' if '--pilot' in sys.argv else 'confirmation-unicode';dest=OUT/label;dest.mkdir(exist_ok=False)
 manifest=json.loads((ROOT/'results/manifest.json').read_text());pages=[x for x in manifest if x['type']=='scan' and x['split']==('pilot' if label=='pilot-unicode' else 'confirm')]
 if label=='pilot-unicode':pages=pages[:3]
 rows=[]
 for x in pages:
  path=dest/(x['id']+'.pdf');truth=normalize_text(x['truth'])
  with fitz.open(ROOT/x['pdf']) as d:
   p=d[0];before=p.get_pixmap().samples
   p.insert_font(fontname='controlfont',fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
   spare=p.insert_textbox(p.rect+ (10,10,-10,-10),truth,fontsize=4,fontname='controlfont',render_mode=3)
   assert spare>=0,'Text layer does not fit'
   d.save(path)
  with fitz.open(path) as d:
   text=d[0].get_text();after=d[0].get_pixmap().samples
  (dest/(x['id']+'.txt')).write_text(text)
  assert normalize_text(text)==truth,'Incomplete text layer'
  assert before==after,'Visible pixels changed'
  _,feat=storage.features(path)
  rows.append(dict(id=x['id'],**feat,content_f1=f1(text,x['truth']),normalized_exact=True,pixels_equal=True,render_sha256=hashlib.sha256(after).hexdigest(),pdf_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
 with (OUT/(label+'-raw.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 n=len(rows);v=np.array([r['content_f1'] for r in rows]);ix=np.random.default_rng(20261026).integers(0,n,(10000,n))
 s=dict(n=n,construction_gates_passed=n,content_f1=dict(mean=float(v.mean()),ci=np.quantile(v[ix].mean(1),[.025,.975]).tolist()),unnecessary_scan_dispatch={})
 for rule in ['text_first','largest_first','union_first']:
  k=sum(r[rule]=='scan' for r in rows);s['unnecessary_scan_dispatch'][rule]=dict(k=k,n=n,wilson_ci=wilson(k,n))
 s.update(bootstrap_draws=10000,seed=20261026,runtime_seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,pymupdf_version=fitz.VersionBind)
 (OUT/(label+'-summary.json')).write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
if __name__=='__main__':main()
