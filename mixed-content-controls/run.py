"""Measure embedded-text loss and a frozen raster-coverage dispatch safeguard."""
import os
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false')
import sys,json,time,csv,math,resource,collections,hashlib
from pathlib import Path
import numpy as np
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'scripts'))
from source_text_metric import normalize_text
HEADER='ARCHIVED DOCUMENT CONTENT'
def f1(pred,truth):
 a=collections.Counter(normalize_text(pred).split());b=collections.Counter(normalize_text(truth).split())
 return 2*sum((a&b).values())/(sum(a.values())+sum(b.values()))
def features(path):
 t=time.perf_counter()
 with pymupdf.open(path) as d:
  p=d[0];s=p.get_text();n=len(''.join(s.split()));k=len(p.get_drawings())
  coverage=max([(pymupdf.Rect(im['bbox'])&p.rect).get_area()/p.rect.get_area() for im in p.get_image_info()] or [0])
 old='scan' if n<20 else 'table' if k>=8 else 'digital'
 return s,dict(characters=n,drawings=k,coverage=coverage,text_first=old,image_first='scan' if coverage>=.5 else old,seconds=time.perf_counter()-t)
def save(name,rows):
 with (OUT/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def wilson(k,n):
 z=1.95996398454;p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [mid-h,mid+h]
def main():
 pilot='--pilot' in sys.argv; label='pilot' if pilot else 'confirm'
 if (OUT/(label+'-summary.json')).exists():raise RuntimeError('Completed outputs exist; use a new output directory')
 start=time.perf_counter();manifest=json.loads((ROOT/'results/manifest.json').read_text())
 pages=[x for x in manifest if x['split']==label]
 if pilot:pages=[x for x in pages if x['type']=='scan'][:3]
 (OUT/label).mkdir(exist_ok=True);rows=[];scores=[]
 for x in pages:
  paths=[('original',ROOT/x['pdf'])]
  if x['type']=='scan':
   if pilot:
    dest=OUT/label/(x['id']+'.pdf')
    with pymupdf.open(ROOT/x['pdf']) as d:d[0].insert_text((12,12),HEADER,fontsize=8);d.save(dest)
   else:dest=ROOT/'routing-diagnostics/header-scans'/Path(x['pdf']).name
   paths.append(('header',dest))
  for condition,path in paths:
   for repeat in range(3):
    s,feat=features(path);rows.append(dict(id=x['id'],truth=x['type'],condition=condition,repeat=repeat,**feat))
    if repeat==0 and x['type']=='scan':
     (OUT/label/(x['id']+'-'+condition+'.txt')).write_text(s)
     scores.append(dict(id=x['id'],condition=condition,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),content_f1=f1(s,x['truth']),full_page_f1=f1(s,x['truth']+(' '+HEADER if condition=='header' else '')),archived_ocr_f1=f1((ROOT/f"results/parsed/pymupdf4llm_{x['id']}.txt").read_text(),x['truth'])))
 save(label+'-features.csv',rows);save(label+'-scores.csv',scores)
 rng=np.random.default_rng(20261025);summary={'bootstrap_draws':10000,'seed':20261025,'conditions':{}}
 for condition in ['original','header']:
  rr=[r for r in rows if r['condition']==condition and r['repeat']==0];ss=[r for r in scores if r['condition']==condition];idx=rng.integers(0,len(ss),(10000,len(ss)))
  stats={}
  for key in ['content_f1','full_page_f1','archived_ocr_f1']:
   v=np.array([r[key] for r in ss]);stats[key]={'mean':float(v.mean()),'ci':np.quantile(v[idx].mean(1),[.025,.975]).tolist()}
  for key in ['text_first','image_first']:
   k=sum(r[key]==r['truth'] for r in rr);stats[key]={'correct':k,'n':len(rr),'wilson_ci':wilson(k,len(rr))}
  stats['n_scans']=len(ss);summary['conditions'][condition]=stats
 summary['pass_seconds']=[sum(r['seconds'] for r in rows if r['repeat']==i) for i in range(3)]
 summary['runtime_seconds']=time.perf_counter()-start;summary['peak_rss_mib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024;summary['pymupdf_version']=pymupdf.VersionBind
 (OUT/(label+'-summary.json')).write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
