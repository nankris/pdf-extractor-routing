"""Paired image-storage control; all thresholds are frozen in PLAN.md."""
import os
os.environ.update(OMP_NUM_THREADS='2', MKL_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', TOKENIZERS_PARALLELISM='false')
import csv, hashlib, io, json, resource, sys, time
from pathlib import Path
import numpy as np
import pymupdf as fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mixed-content-controls'))
from run import f1, wilson, HEADER
OUT=Path(__file__).resolve().parent

def union_area(rects):
 xs=sorted({x for r in rects for x in (r.x0,r.x1)})
 total=0.
 for left,right in zip(xs,xs[1:]):
  spans=sorted((r.y0,r.y1) for r in rects if r.x0<right and r.x1>left)
  end=-float('inf'); height=0.
  for a,b in spans:
   height+=max(0,b-max(a,end));end=max(end,b)
  total+=(right-left)*height
 return total

def features(path):
 start=time.perf_counter()
 with fitz.open(path) as d:
  p=d[0];text=p.get_text();chars=len(''.join(text.split()));drawings=len(p.get_drawings())
  rects=[fitz.Rect(i['bbox']) & p.rect for i in p.get_image_info()]
  largest=max([r.get_area()/p.rect.get_area() for r in rects] or [0])
  union=union_area(rects)/p.rect.get_area()
 old='scan' if chars<20 else 'table' if drawings>=8 else 'digital'
 return text,dict(characters=chars,images=len(rects),largest_coverage=largest,union_coverage=union,text_first=old,largest_first='scan' if largest>=.5 else old,union_first='scan' if union>=.5 else old,seconds=time.perf_counter()-start)

def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()

def variants(item,dest):
 with fitz.open(ROOT/item['pdf']) as src:
  p=src[0];images=p.get_images(full=True);assert len(images)==1
  im=Image.open(io.BytesIO(src.extract_image(images[0][0])['image'])).convert('RGB')
  original_size=p.rect
  assert fitz.Rect(p.get_image_info()[0]['bbox']) == p.rect
  size=fitz.Rect(0,0,im.width,im.height);bbox=size
  scale=im.width/original_size.width
 parts=[im.crop((0,i*im.height//4,im.width,(i+1)*im.height//4)) for i in range(4)]
 reconstructed=Image.new('RGB',im.size)
 for i,part in enumerate(parts):reconstructed.paste(part,(0,i*im.height//4))
 assert im.tobytes()==reconstructed.tobytes()
 paths={}
 for label,pieces in [('single',[im]),('strips',parts)]:
  path=dest/(item['id']+'-'+label+'.pdf');d=fitz.open();p=d.new_page(width=size.width,height=size.height)
  offset=0
  for part in pieces:
   rect=fitz.Rect(bbox.x0,bbox.y0+bbox.height*offset/im.height,bbox.x1,bbox.y0+bbox.height*(offset+part.height)/im.height)
   p.insert_image(rect,stream=png(part));offset+=part.height
  p.insert_text((12*scale,12*scale),HEADER,fontsize=8*scale);d.save(path);d.close();paths[label]=path
 # Render at native raster resolution. Equal pixels rule out a visible-content change.
 rendered=[]
 for path in paths.values():
  with fitz.open(path) as d:rendered.append(d[0].get_pixmap(matrix=fitz.Matrix(im.width/bbox.width,im.height/bbox.height)).samples)
 assert rendered[0]==rendered[1], 'Paired rendering differs'
 return paths,hashlib.sha256(rendered[0]).hexdigest()

def main():
 split='pilot' if '--pilot' in sys.argv else 'confirm'
 label='pilot-aligned' if split=='pilot' else 'confirmation';dest=OUT/label
 if dest.exists():raise RuntimeError('Output already exists; preserve completed and partial runs')
 dest.mkdir();start=time.perf_counter()
 # Geometry checks include overlap, adjacency, and empty input.
 assert union_area([])==0
 assert union_area([fitz.Rect(0,0,2,2),fitz.Rect(1,0,3,2)])==6
 manifest=json.loads((ROOT/'results/manifest.json').read_text())
 pages=[x for x in manifest if x['split']==split]
 if split=='pilot':pages=[x for x in pages if x['type']=='scan'][:3]
 rows=[];integrity=[]
 for x in pages:
  paths={'original':ROOT/x['pdf']}
  if x['type']=='scan':
   new,h=variants(x,dest);paths.update(new);integrity.append(dict(id=x['id'],render_sha256=h,pixels_equal=True))
  for condition,path in paths.items():
   for repeat in range(3):
    text,feat=features(path)
    rows.append(dict(id=x['id'],truth=x['type'],condition=condition,repeat=repeat,**feat,content_f1=f1(text,x['truth']) if x['type']=='scan' else '',pdf_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    if repeat==0 and condition!='original':(dest/(x['id']+'-'+condition+'.txt')).write_text(text)
 with (OUT/(label+'-raw.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 rng=np.random.default_rng(20261025);summary={'conditions':{},'bootstrap_draws':10000,'seed':20261025,'integrity':integrity}
 for condition in ['original','single','strips']:
  rr=[r for r in rows if r['condition']==condition and r['repeat']==0];s={}
  for rule in ['text_first','largest_first','union_first']:
   k=sum(r[rule]==r['truth'] for r in rr);s[rule]=dict(correct=k,n=len(rr),wilson_ci=wilson(k,len(rr)))
  vals=np.array([r['content_f1'] for r in rr if r['truth']=='scan']);ix=rng.integers(0,len(vals),(10000,len(vals)))
  s['content_f1']=dict(mean=float(vals.mean()),ci=np.quantile(vals[ix].mean(1),[.025,.975]).tolist())
  summary['conditions'][condition]=s
 summary.update(runtime_seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,pymupdf_version=fitz.VersionBind,pass_seconds=[sum(r['seconds'] for r in rows if r['repeat']==i) for i in range(3)])
 (OUT/(label+'-summary.json')).write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='integrity'},indent=2))
if __name__=='__main__':main()
