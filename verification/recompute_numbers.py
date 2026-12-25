"""Read-only recomputation of every displayed statistical result."""
import os
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false')
import collections,csv,hashlib,importlib.util,json,re,sys,time,resource
from pathlib import Path
import numpy as np
import pymupdf as fitz
ROOT=Path(__file__).resolve().parents[1];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'mixed-content-controls'))
from run import f1,wilson,normalize_text
sys.path.insert(0,str(ROOT/'scripts'))
from source_text_metric import edit_similarity
spec=importlib.util.spec_from_file_location('storage',ROOT/'image-storage-ablation/run.py');storage=importlib.util.module_from_spec(spec);spec.loader.exec_module(storage)
def read(p):return json.loads((ROOT/p).read_text())
def csvrows(p):return list(csv.DictReader((ROOT/p).open()))
def equal(a,b):assert np.allclose(a,b,atol=1e-12,rtol=0),(a,b)
def estimate(v,ix):
 v=np.array(v);return dict(mean=float(v.mean()),ci=np.quantile(v[ix].mean(1),[.025,.975]).tolist())
start=time.perf_counter();m=read('results/manifest.json');pages=[x for x in m if x['split']=='confirm'];scans=[x for x in pages if x['type']=='scan'];engines=['pymupdf','pymupdf4llm','docling','tesseract'];types=['digital','table','scan'];policy=[0,2,3]
raw=csvrows('results/raw_metrics.csv');lookup={(r['id'],r['engine']):r for r in raw if r['split']=='confirm'}
assert len(lookup)==360 and len(pages)==90 and len(scans)==30
# Reproduce the archived stratified bootstrap using the saved analysis seed, without editing old outputs.
seed=int(re.search(r'default_rng\((\d+)\)',(ROOT/'scripts/analyze.py').read_text()).group(1));ix=np.random.default_rng(seed).integers(0,30,(3,10000,30))
a=np.array([[[float(lookup[x['id'],e]['accuracy']) for e in engines] for x in sorted(pages,key=lambda x:x['id']) if x['type']==t] for t in types]);lat=np.array([[[float(lookup[x['id'],e]['latency_s']) for e in engines] for x in sorted(pages,key=lambda x:x['id']) if x['type']==t] for t in types]);boot=np.stack([a[t][ix[t]].mean(1) for t in range(3)])
router=float(np.mean([a[t,:,policy[t]].mean() for t in range(3)]));best=float(a.mean((0,1)).max());delta=np.mean([boot[t,:,policy[t]] for t in range(3)],axis=0)-boot.mean(0).max(1)
original=dict(router_accuracy=router,best_single_accuracy=best,accuracy_gain=router-best,accuracy_gain_ci=np.quantile(delta,[.025,.975]).tolist(),router_latency_s=float(np.mean([lat[t,:,policy[t]].mean() for t in range(3)])),best_single_latency_s=float(lat[:,:,1].mean()))
s=read('results/summary.json')
for k,v in original.items():equal(v,s[k])
original['latency_ratio']=original['router_latency_s']/original['best_single_latency_s'];original['per_type']=a.mean(1).tolist()
# Recompute scan scores from actual saved strings, then paired confidence intervals.
ix=np.random.default_rng(20261024).integers(0,30,(10000,30));values={};diagnostics={}
for e in engines:
 vals={'f1':[],'nes':[],'reversed_nes':[]}
 for x in scans:
  text=(ROOT/f"results/parsed/{e}_{x['id']}.txt").read_text();vals['f1'].append(f1(text,x['truth']));vals['nes'].append(edit_similarity(text,x['truth']));vals['reversed_nes'].append(edit_similarity(text,' '.join(reversed(normalize_text(x['truth']).split()))))
 values[e]=vals;diagnostics[e]={k:estimate(v,ix) for k,v in vals.items()}
 for k,v in diagnostics[e].items():
  for stat,num in v.items():equal(num,read('routing-diagnostics/summary.json')['scan_metrics'][e][k][stat])
diffs={}
for e in ['tesseract','docling']:
 diffs[e]=estimate(np.array(values['pymupdf4llm']['f1'])-values[e]['f1'],ix)
 for k,v in diffs[e].items():equal(v,read('routing-diagnostics/summary.json')['paired_differences'][e]['f1'][k])
# Re-extract every mixed and storage variant, recompute counts and their original bootstrap order.
controls={}
for family,conditions,rawfile,summaryfile,columns in [
 ('mixed',['original','header'],'mixed-content-controls/confirm-features.csv','mixed-content-controls/confirm-summary.json',['text_first','image_first']),
 ('storage',['original','single','strips'],'image-storage-ablation/confirmation-raw.csv','image-storage-ablation/confirmation-summary.json',['text_first','largest_first','union_first'])]:
 rng=np.random.default_rng(20261025);allrows=[r for r in csvrows(rawfile) if r['repeat']=='0'];out={};saved=read(summaryfile)
 for c in conditions:
  rr=[r for r in allrows if r['condition']==c];scores=[];full=[]
  for r in rr:
   x=next(x for x in pages if x['id']==r['id'])
   if c=='original':path=ROOT/x['pdf']
   elif c=='header':path=ROOT/'routing-diagnostics/header-scans'/Path(x['pdf']).name
   else:path=ROOT/'image-storage-ablation/confirmation'/(x['id']+'-'+c+'.pdf')
   text,feat=storage.features(path)
   for col in columns:assert r[col]==feat['largest_first' if col=='image_first' else col]
   if x['type']=='scan':scores.append(f1(text,x['truth']));full.append(f1(text,x['truth']+(' ARCHIVED DOCUMENT CONTENT' if c=='header' else '')))
  idx=rng.integers(0,len(scores),(10000,len(scores)));stats={'content_f1':estimate(scores,idx)}
  if family=='mixed':stats['full_page_f1']=estimate(full,idx)
  for col in columns:
   k=sum(r[col]==r['truth'] for r in rr);stats[col]={'correct':k,'n':len(rr),'wilson_ci':wilson(k,len(rr))}
  for k,v in stats.items():
   for stat,num in v.items():equal(num,saved['conditions'][c][k][stat])
  out[c]=stats
 controls[family]=out
# Verify paired storage renders anew, not only recorded integrity flags.
for x in scans:
 imgs=[]
 for c in ['single','strips']:
  with fitz.open(ROOT/'image-storage-ablation/confirmation'/(x['id']+'-'+c+'.pdf')) as d:imgs.append(d[0].get_pixmap().samples)
 assert imgs[0]==imgs[1]
# OCR-disabled archived strings and searchable-layer exact-text/render gates.
assert all(not normalize_text((ROOT/'routing-diagnostics/ocr-disabled'/(x['id']+'.txt')).read_text()) for x in scans)
rr=csvrows('searchable-layer-control/confirmation-unicode-raw.csv');saved=read('searchable-layer-control/confirmation-unicode-summary.json')
for x,r in zip(scans,rr):
 assert x['id']==r['id']
 path=ROOT/'searchable-layer-control/confirmation-unicode'/(x['id']+'.pdf');text,feat=storage.features(path)
 assert normalize_text(text)==normalize_text(x['truth']) and f1(text,x['truth'])==1
 for col in ['text_first','largest_first','union_first']:assert feat[col]==r[col]
 with fitz.open(path) as d:after=d[0].get_pixmap().samples
 with fitz.open(ROOT/x['pdf']) as d:before=d[0].get_pixmap().samples
 assert before==after
for col,v in saved['unnecessary_scan_dispatch'].items():
 k=sum(r[col]=='scan' for r in rr);equal(k,v['k']);equal(wilson(k,len(rr)),v['wilson_ci'])
result=dict(original=original,scan_metrics=diagnostics,paired_differences=diffs,controls=controls,searchable=saved,ocr_disabled_nonempty=0,storage_render_equal=30,searchable_render_equal=30,runtime_seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
(OUT/'recomputed_numbers_2026-10-26.json').write_text(json.dumps(result,indent=2));print(json.dumps({'all_checks_passed':True,'runtime_seconds':result['runtime_seconds'],'peak_rss_mib':result['peak_rss_mib']}))
