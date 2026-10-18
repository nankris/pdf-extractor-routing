"""Public HF inputs -> deterministic, independently labelled single-page PDFs."""
import requests,json,hashlib,io,textwrap
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.platypus import Table,TableStyle
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'results'; (OUT/'pdfs').mkdir(parents=True,exist_ok=True)
def rows(ds,config='default',offset=0):
 r=requests.get('https://datasets-server.huggingface.co/rows',params=dict(dataset=ds,config=config,split='test',offset=offset,length=100),timeout=90);r.raise_for_status();return r.json()['rows']
def clean(s):
 return ' '.join(str(s).replace('–','-').replace('—','-').replace('’',"'").encode('latin-1','replace').decode('latin-1').split())
manifest=[]
def add(split,typ,idx,source,sourceid,text=None,table=None,image=None):
 ident=f'{split}_{typ}_{idx:03d}';path=OUT/'pdfs'/f'{ident}.pdf'; fields=[]
 if image:
  im=Image.open(io.BytesIO(requests.get(image,timeout=60).content)).convert('RGB'); im.save(path,'PDF',resolution=100)
 else:
  c=canvas.Canvas(str(path),pagesize=(842,595))
  if table:
   data=[[clean(x)[:34] for x in row[:6]] for row in table[:13]]
   width=720/max(map(len,data)); data=[r+['']*(max(map(len,data))-len(r)) for r in data]
   # Wrap each cell using explicit newlines, preserving independent source content.
   wrapped=[['\n'.join(textwrap.wrap(x,width=max(8,int(width/4.5)) )) for x in r] for r in data]
   t=Table(wrapped,colWidths=[width]*len(data[0]));t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,'black'),('FONT',(0,0),(-1,-1),'Helvetica',8),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
   w,h=t.wrap(720,500);assert h<500,(ident,h);t.drawOn(c,50,545-h);fields=[x for row in data for x in row if x];text=' '.join(fields)
  else:
   text=clean(text); y=540
   for line in textwrap.wrap(text,110):c.setFont('Helvetica',11);c.drawString(50,y,line);y-=16
   assert y>30
  c.save()
 manifest.append(dict(id=ident,split=split,type=typ,source=source,source_id=sourceid,pdf=f'results/pdfs/{ident}.pdf',sha256=hashlib.sha256(path.read_bytes()).hexdigest(),truth=text,fields=fields))
if (OUT/'manifest.json').exists():print('manifest exists; no rebuild');raise SystemExit
ag=rows('fancyzhx/ag_news')
for i in range(5):
 add('pilot','digital',i,'fancyzhx/ag_news',i,text=ag[i]['row']['text'])
 # Image-only synthetic pilot scans, distinct AG News passages.
 ident=f'pilot_scan_{i:03d}';tmp=OUT/'pilot_temp.pdf';c=canvas.Canvas(str(tmp));s=clean(ag[i+5]['row']['text']);y=780
 for line in textwrap.wrap(s,85):c.drawString(40,y,line);y-=18
 c.save()
 import pymupdf
 d=pymupdf.open(tmp);pix=d[0].get_pixmap(dpi=120);im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB');p=OUT/'pdfs'/f'{ident}.pdf';im.save(p,'PDF',resolution=120);tmp.unlink()
 manifest.append(dict(id=ident,split='pilot',type='scan',source='fancyzhx/ag_news',source_id=i+5,pdf=f'results/pdfs/{ident}.pdf',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),truth=s,fields=[]))
r=requests.get('https://huggingface.co/datasets/Rathan/wikisql/resolve/main/wikisql/dev.tables.jsonl',timeout=90);r.raise_for_status();(OUT/'pilot_tables_source.jsonl').write_text(r.text)
for i,line in enumerate(r.text.splitlines()[:5]):
 t=json.loads(line);add('pilot','table',i,'Rathan/wikisql',t['id'],table=[t['header']]+t['rows'][:12])
for i,row in enumerate(rows('fancyzhx/dbpedia_14','dbpedia_14')[:30]):add('confirm','digital',i,'fancyzhx/dbpedia_14',row['row_idx'],text=row['row']['content'])
seen=set();offset=0
while len(seen)<30:
 for item in rows('lighteval/wikitablequestions',offset=offset):
  t=item['row']['table'];key=t['name']
  if key in seen:continue
  add('confirm','table',len(seen),'lighteval/wikitablequestions',key,table=[t['header']]+t['rows'][:12]);seen.add(key)
  if len(seen)==30:break
 offset+=100
for i,item in enumerate(rows('nielsr/funsd')[:30]):
 r=item['row'];add('confirm','scan',i,'nielsr/funsd',r['id'],text=' '.join(r['words']),image=r['image']['src'])
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2));print('BUILT',len(manifest),flush=True)
