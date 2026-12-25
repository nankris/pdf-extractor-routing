"""Frozen scoring and PDF dispatch diagnostics; existing artifacts are read only."""
import os
os.environ.update(OMP_NUM_THREADS='2', MKL_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', TOKENIZERS_PARALLELISM='false')
import sys,json,time,csv,collections,math,hashlib,resource,importlib.metadata
from pathlib import Path
import numpy as np
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_text_metric import normalize_text,edit_similarity
OUT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'results/manifest.json').read_text())
engines=['pymupdf','pymupdf4llm','docling','tesseract']

def save_csv(name,rows):
 with (OUT/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def classify(path):
 start=time.perf_counter()
 with pymupdf.open(path) as d:
  p=d[0]; chars=len(''.join(p.get_text().split()));drawings=len(p.get_drawings())
 kind='scan' if chars<20 else 'table' if drawings>=8 else 'digital'
 return dict(predicted=kind,characters=chars,drawings=drawings,seconds=time.perf_counter()-start)
def wilson(k,n):
 z=1.959963984540054;p=k/n;den=1+z*z/n
 mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [mid-half,mid+half]
def interval(x):return np.quantile(x,[.025,.975]).tolist()
def estimate(x,idx):
 x=np.asarray(x);return dict(mean=float(x.mean()),ci=interval(x[idx].mean(axis=1)))

def pilot():
 import pymupdf4llm
 rows=[]
 for x in [x for x in manifest if x['split']=='pilot' and x['type']=='scan'][:3]:
  t=time.perf_counter();s=pymupdf4llm.to_markdown(str(ROOT/x['pdf']),use_ocr=False)
  rows.append(dict(id=x['id'],seconds=time.perf_counter()-t,normalized_characters=len(normalize_text(s))))
 save_csv('pilot.csv',rows)
 print(json.dumps(rows),flush=True)

def main():
 start=time.perf_counter();rng=np.random.default_rng(20261024);idx=rng.integers(0,30,(10000,30))
 pages=[x for x in manifest if x['split']=='confirm'];scans=[x for x in pages if x['type']=='scan']
 metrics=[];values={}
 for e in engines:
  er=[]
  for x in scans:
   pred=(ROOT/f"results/parsed/{e}_{x['id']}.txt").read_text();truth=x['truth']
   a=collections.Counter(normalize_text(pred).split());b=collections.Counter(normalize_text(truth).split());hits=sum((a&b).values());p=hits/sum(a.values()) if a else 0;r=hits/sum(b.values());f=2*hits/(sum(a.values())+sum(b.values()))
   reversed_truth=' '.join(reversed(normalize_text(truth).split()))
   assert collections.Counter(reversed_truth.split())==b
   row=dict(id=x['id'],engine=e,precision=p,recall=r,f1=f,nes=edit_similarity(pred,truth),reversed_nes=edit_similarity(pred,reversed_truth),hits=hits,predicted_words=sum(a.values()),reference_words=sum(b.values()))
   metrics.append(row);er.append(row)
  values[e]={k:np.array([r[k] for r in er]) for k in ['precision','recall','f1','nes','reversed_nes']}
 summary={'n_scans':30,'bootstrap_draws':10000,'seed':20261024,'scan_metrics':{e:{k:estimate(v,idx) for k,v in a.items()} for e,a in values.items()}}
 summary['paired_differences']={e:{k:estimate(values['pymupdf4llm'][k]-values[e][k],idx) for k in ['f1','nes','reversed_nes']} for e in ['tesseract','docling']}
 save_csv('scan_metrics.csv',metrics)
 # Actual classifier calls, serial repeated passes; no extraction latency mixing.
 routes=[]
 for repeat in range(3):
  for x in pages:routes.append(dict(id=x['id'],truth=x['type'],repeat=repeat,**classify(ROOT/x['pdf'])))
 save_csv('classifier.csv',routes)
 first=routes[:90];summary['classifier']={'correct':sum(x['truth']==x['predicted'] for x in first),'n':90,'confusion':dict(collections.Counter(x['truth']+' -> '+x['predicted'] for x in first)),'pass_seconds':[sum(x['seconds'] for x in routes if x['repeat']==i) for i in range(3)]}
 old=list(csv.DictReader((ROOT/'results/raw_metrics.csv').open()));lookup={(r['id'],r['engine']):float(r['accuracy']) for r in old};policy={'digital':'pymupdf','table':'docling','scan':'tesseract'};route_lookup={r['id']:policy[r['predicted']] for r in first}
 replay=[];boot_router=np.zeros(10000);boot_single=np.zeros((10000,4));point_router=0;point_single=np.zeros(4)
 for kind in ['digital','table','scan']:
  pp=[x for x in pages if x['type']==kind];draw=rng.integers(0,30,(10000,30));rv=np.array([lookup[x['id'],route_lookup[x['id']]] for x in pp]);sv=np.array([[lookup[x['id'],e] for e in engines] for x in pp]);boot_router+=rv[draw].mean(1)/3;boot_single+=sv[draw].mean(1)/3;point_router+=rv.mean()/3;point_single+=sv.mean(0)/3
  for x,v in zip(pp,rv):replay.append(dict(id=x['id'],truth=kind,engine=route_lookup[x['id']],accuracy=v))
 save_csv('replay.csv',replay);summary['replay']={'accuracy':point_router,'ci':interval(boot_router),'difference_from_best_single':float(point_router-point_single.max()),'difference_ci':interval(boot_router-boot_single.max(1))}
 stress=[];(OUT/'header-scans').mkdir(exist_ok=True)
 header='ARCHIVED DOCUMENT CONTENT'
 assert len(header)==25
 for x in scans:
  dest=OUT/'header-scans'/Path(x['pdf']).name
  if not dest.exists():
   with pymupdf.open(ROOT/x['pdf']) as d:
    d[0].insert_text((12,12),header,fontsize=8);d.save(dest)
  stress.append(dict(id=x['id'],sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),**classify(dest)))
 save_csv('header_stress.csv',stress)
 original=sum(r['truth']=='scan' and r['predicted']=='scan' for r in first);modified=sum(r['predicted']=='scan' for r in stress)
 summary['stress']={'original_scan_detection':original,'modified_scan_detection':modified,'n':30,'original_wilson_ci':wilson(original,30),'modified_wilson_ci':wilson(modified,30),'header':header}
 import pymupdf4llm
 (OUT/'ocr-disabled').mkdir(exist_ok=True);off=[]
 for x in scans:
  dest=OUT/'ocr-disabled'/f"{x['id']}.txt";t=time.perf_counter()
  if not dest.exists():dest.write_text(pymupdf4llm.to_markdown(str(ROOT/x['pdf']),use_ocr=False))
  s=dest.read_text();off.append(dict(id=x['id'],normalized_characters=len(normalize_text(s)),nes=edit_similarity(s,x['truth']),seconds=time.perf_counter()-t))
 save_csv('ocr_disabled.csv',off);summary['ocr_disabled']={'n':30,'nonempty':sum(x['normalized_characters']>0 for x in off),'mean_nes':float(np.mean([x['nes'] for x in off]))}
 summary['runtime_seconds']=time.perf_counter()-start;summary['peak_rss_mib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
 summary['versions']={p:importlib.metadata.version(p) for p in ['pymupdf','pymupdf4llm','pymupdf-layout','numpy','rapidfuzz']}
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':pilot() if '--pilot' in sys.argv else main()
