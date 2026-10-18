"""Resumable serial engine workers. Run only as detached VM process."""
import os
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_XET='1')
import sys,time,json,subprocess,threading,signal,traceback,re,resource,collections,importlib.metadata
from pathlib import Path
import psutil
from source_text_metric import edit_similarity,normalize_text
ROOT=Path(__file__).resolve().parent.parent;os.chdir(ROOT);OUT=ROOT/'results';(OUT/'parsed').mkdir(exist_ok=True);(OUT/'records').mkdir(exist_ok=True)
ENGINES=['pymupdf','pymupdf4llm','docling','tesseract']
def cells_md(text):
 cells=[]
 for l in text.splitlines():
  if '|' not in l:continue
  v=[x.strip() for x in l.strip().strip('|').split('|')]
  if all(re.fullmatch('[: -]*',x) for x in v):continue
  cells.extend(x for x in v if x)
 return cells
def worker(engine,split):
 start=time.perf_counter()
 import pymupdf
 if engine=='pymupdf4llm':import pymupdf4llm
 if engine=='docling':
  import torch;torch.set_num_threads(2)
  from docling.document_converter import DocumentConverter,PdfFormatOption
  from docling.datamodel.base_models import InputFormat
  from docling.datamodel.pipeline_options import PdfPipelineOptions,RapidOcrOptions,AcceleratorOptions,AcceleratorDevice
  opt=PdfPipelineOptions();opt.do_ocr=True;opt.do_table_structure=True;opt.ocr_options=RapidOcrOptions();opt.accelerator_options=AcceleratorOptions(num_threads=2,device=AcceleratorDevice.CUDA)
  converter=DocumentConverter(format_options={InputFormat.PDF:PdfFormatOption(pipeline_options=opt)})
 if engine=='tesseract':from pdf2image import convert_from_path
 if engine in ['docling','pymupdf4llm']:
  warm=next(x for x in json.loads((OUT/'manifest.json').read_text()) if x['split']=='pilot' and x['type']=='digital')['pdf']
  if engine=='docling':converter.convert(warm)
  else:pymupdf4llm.to_markdown(warm)
 print('STARTUP_AND_WARMUP',engine,time.perf_counter()-start,flush=True)
 for item in json.loads((OUT/'manifest.json').read_text()):
  if item['split']!=split:continue
  key=f"{engine}_{item['id']}";dest=OUT/'records'/f'{key}.json'
  if dest.exists():continue
  text='';cells=[];err=None;peak=[0];running=[True]
  def monitor():
   proc=psutil.Process()
   while running[0]:
    try:peak[0]=max(peak[0],sum(p.memory_info().rss for p in [proc]+proc.children(recursive=True) if p.is_running()))
    except psutil.Error:pass
    time.sleep(.025)
  t=threading.Thread(target=monitor,daemon=True);t.start();begin=time.perf_counter()
  def timeout(*args):raise TimeoutError('120 second page timeout')
  signal.signal(signal.SIGALRM,timeout);signal.alarm(120)
  try:
   pdf=item['pdf']
   if engine=='pymupdf':
    with pymupdf.open(pdf) as d:
     text='\n'.join(p.get_text(sort=True) for p in d)
     for p in d:
      for table in p.find_tables().tables:
       cells.extend(str(x) for row in table.extract() for x in row if x)
   elif engine=='pymupdf4llm':text=pymupdf4llm.to_markdown(pdf);cells=cells_md(text)
   elif engine=='docling':
    doc=converter.convert(pdf).document;text=doc.export_to_markdown()
    for table in doc.tables:
     cells.extend(c.text for c in table.data.table_cells if c.text)
   else:
    texts=[]
    for i,im in enumerate(convert_from_path(pdf,dpi=300,thread_count=2)):
     tmp=OUT/f'tess_{os.getpid()}.png';im.save(tmp)
     texts.append(subprocess.check_output(['tesseract',str(tmp),'stdout','-l','eng','--psm','3'],stderr=subprocess.DEVNULL,timeout=110).decode());tmp.unlink()
    text='\n'.join(texts)
  except Exception as e:err=repr(e);traceback.print_exc()
  finally:
   elapsed=time.perf_counter()-begin
   signal.alarm(0);running[0]=False;t.join()
  # Persist parsed text BEFORE score so downstream runs have originals even on scoring failure.
  (OUT/'parsed'/f'{key}.txt').write_text(text)
  (OUT/'parsed'/f'{key}.cells.json').write_text(json.dumps(cells))
  truth=item['truth'];nes=edit_similarity(text,truth)
  if item['type']=='table':
   a=collections.Counter(normalize_text(x) for x in cells if normalize_text(x));b=collections.Counter(normalize_text(x) for x in item['fields'] if normalize_text(x));hit=sum((a&b).values());f1=2*hit/(sum(a.values())+sum(b.values())) if a or b else 1;score=f1
  else:
   a=collections.Counter(normalize_text(text).split());b=collections.Counter(normalize_text(truth).split());hit=sum((a&b).values());f1=None;score=nes
  if err:score=0;elapsed=120
  record=dict(id=item['id'],split=split,type=item['type'],engine=engine,accuracy=score,nes=nes,cell_f1=f1,lost_fields=sum(b.values())-hit,total_fields=sum(b.values()),latency_s=elapsed,peak_rss_mb=peak[0]/2**20,highwater_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,error=err)
  tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(record));tmp.replace(dest)
  print('RESULT',key,'accuracy',round(score,4),'seconds',round(elapsed,3),'RSS_MB',round(peak[0]/2**20,1),'error',err,flush=True)
if __name__=='__main__':
 if len(sys.argv)>2:worker(sys.argv[1],sys.argv[2])
 else:
  split=sys.argv[1]
  versions={p:importlib.metadata.version(p) for p in ['pymupdf','pymupdf4llm','docling','pdf2image','rapidfuzz','rapidocr','torch']}
  (OUT/'versions.json').write_text(json.dumps(versions,indent=2));print(versions,flush=True);print(subprocess.getoutput('nvidia-smi'),flush=True)
  for engine in ENGINES:
   rc=subprocess.call([sys.executable,__file__,engine,split]);print('WORKER_EXIT',engine,rc,flush=True)
  print('FINISHED',split,flush=True)
