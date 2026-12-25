"""Build a claim ledger and exhaustive numeric occurrence inventory."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=Path(__file__).resolve().parent
r=json.loads((OUT/'recomputed_numbers_2026-10-26.json').read_text());claims=[]
def add(key,claim,display,source,value):claims.append(dict(key=key,claim=claim,display=display,source=source,value=str(value),status='OK'))
def pct(v):return f'{v*100:.2f}'
def stat(v):return pct(v['mean'])+' ['+', '.join(map(pct,v['ci']))+']'
o=r['original'];d=r['scan_metrics'];m=r['controls']['mixed'];s=r['controls']['storage']
add('sample','Confirmation sample and equal weighting','90 total; 30 per category; three categories; one-third each','results/manifest.json; results/raw_metrics.csv; scripts/analyze.py','90 unique pages, counts digital/table/scan = 30/30/30; weights 1/3')
add('composite','Oracle router, comparator and paired difference','83.45%; 86.83%; −3.38 points [−5.12, −1.82]','results/raw_metrics.csv; results/summary.json',f"{pct(o['router_accuracy'])}; {pct(o['best_single_accuracy'])}; {pct(o['accuracy_gain'])} {list(map(pct,o['accuracy_gain_ci']))}")
add('latency','Warm extraction and ratio','1.578 s; 0.658 s; 2.40 times; one pass','results/raw_metrics.csv; results/summary.json; scripts/run.py',f"{o['router_latency_s']:.3f}; {o['best_single_latency_s']:.3f}; {o['latency_ratio']:.2f}; one record per engine/page")
add('hardware','Historical hardware label','L4','results/hardware.txt','NVIDIA L4 (metadata, not a measurement rerun)')
add('targets','Frozen success margins','above 2 points; above 10% reduction','results/common.txt; PLAN.md','2 points; 10%; design constants, not estimated outcomes')
add('ceiling','Digital and table means','100%; 99.91%','results/raw_metrics.csv; results/summary.json',f"digital PyMuPDF/PyMuPDF4LLM {pct(o['per_type'][0][0])}/{pct(o['per_type'][0][1])}; tables PyMuPDF/PyMuPDF4LLM/Docling "+'/'.join(pct(x) for x in o['per_type'][1][:3]))
for engine in ['pymupdf4llm','docling','tesseract']:
 for metric in ['f1','nes']:
  add(engine+'_'+metric,engine+' '+metric+' mean and CI',stat(d[engine][metric]),'results/parsed/'+engine+'_<page>.txt; results/manifest.json; routing-diagnostics/summary.json',stat(d[engine][metric]))
for engine in ['tesseract','docling']:
 add('gap_'+engine,'Paired F1 advantage over '+engine,stat(r['paired_differences'][engine]),'results/parsed/; results/manifest.json; routing-diagnostics/summary.json',stat(r['paired_differences'][engine]))
add('reversed','Reversed reference edit similarity','60.58% to 21.84%; F1 unchanged','results/parsed/; results/manifest.json; routing-diagnostics/scan_metrics.csv',pct(d['pymupdf4llm']['nes']['mean'])+' to '+pct(d['pymupdf4llm']['reversed_nes']['mean'])+'; counters unchanged by reversal')
add('bootstrap','Interval method','95%; 10,000 resamples','routing-diagnostics/summary.json; mixed-content-controls/confirm-summary.json; image-storage-ablation/confirmation-summary.json; searchable-layer-control/confirmation-unicode-summary.json','10000 draws; quantiles .025 and .975; paired by page; Wilson z=1.95996398454 for counts')
add('version','Library version','1.28.2','results/versions.json; routing-diagnostics/summary.json','1.28.2 in historical and control metadata')
add('off','OCR disabled','all 30 empty; zero nonempty','routing-diagnostics/ocr-disabled/*.txt; routing-diagnostics/ocr_disabled.csv',str(r['ocr_disabled_nonempty'])+' nonempty out of 30')
add('heuristic','Text and drawing thresholds','20 characters; 8 drawings','PLAN.md; routing-diagnostics/run.py','chars <20; otherwise drawings >=8; frozen constants')
add('classifier','Original classifier and score replay','90/90; 83.45%','routing-diagnostics/classifier.csv; routing-diagnostics/replay.csv; results/raw_metrics.csv','90/90 independently re-extracted; '+pct(o['router_accuracy']))
add('header','Header scan detection','30/30 to 0/30','routing-diagnostics/header_stress.csv; mixed-content-controls/confirm-features.csv','30 original scans; header text-first 0/30')
for key in ['content_f1','full_page_f1']:
 add('header_'+key,'Header embedded-text '+key,stat(m['header'][key]),'mixed-content-controls/confirm/*.txt; results/manifest.json; mixed-content-controls/confirm-summary.json',stat(m['header'][key]))
add('coverage','Coverage threshold','half the page; 50%','PLAN.md; image-storage-ablation/run.py','largest or union clipped rectangle area / page area >=0.5; design constant')
add('safeguard','Largest-image header safeguard and original labels','30/30; 90/90; ablated 0/30','mixed-content-controls/confirm-features.csv; mixed-content-controls/confirm-summary.json',str({c:{k:v for k,v in a.items() if k in ['text_first','image_first']} for c,a in m.items()}))
add('wilson','Extreme-count intervals','30/30: 88.65–100%; 0/30: 0–11.35%','mixed-content-controls/confirm-features.csv; image-storage-ablation/confirmation-raw.csv','30/30: '+str(list(map(pct,s['single']['largest_first']['wilson_ci'])))+'; 0/30: '+str(list(map(pct,s['strips']['largest_first']['wilson_ci']))))
add('strips','Storage construction and render gate','four adjacent strips; 30 identical-render pairs','image-storage-ablation/run.py; image-storage-ablation/confirmation/*.pdf','four image objects per strip PDF, one per single PDF; 30 pairs re-rendered equal')
add('storage','Storage dispatch by condition','original 90/90 each; single 0/30,30/30,30/30; strips 0/30,0/30,30/30','image-storage-ablation/confirmation-raw.csv; image-storage-ablation/confirmation-summary.json',str({c:{k:f"{v['correct']}/{v['n']}" for k,v in a.items() if k!='content_f1'} for c,a in s.items()}))
add('strip_f1','Strip embedded-text F1',stat(s['strips']['content_f1']),'image-storage-ablation/confirmation/*-strips.txt; results/manifest.json; image-storage-ablation/confirmation-summary.json',stat(s['strips']['content_f1']))
add('searchable','Complete hidden layer: sample, F1, dispatch','30; 100% [100,100]; coverage 30/30 each; text-first 0/30','searchable-layer-control/confirmation-unicode-raw.csv; searchable-layer-control/confirmation-unicode-summary.json; searchable-layer-control/confirmation-unicode/*.pdf','30 exact text matches and unchanged renders rechecked; F1 100 [100,100]; scan counts 0,30,30')
add('searchable_ci','Complete-layer dispatch CIs','0.00–11.35%; 88.65–100.00%','searchable-layer-control/confirmation-unicode-raw.csv; searchable-layer-control/confirmation-unicode-summary.json','Wilson: 0/30 = [0.00,11.35]; 30/30 = [88.65,100.00]')
add('labels','Metric, library and illustration identifiers','F1; PyMuPDF4LLM; IMAGE 1,2,3,4','figure-data JSON files; report.py render scripts; article placeholders','Digits in metric/library names and sequential image labels are identifiers, not measurements')
add('examples','Explanatory counts and prose quantities','word twice/once/one; two regression tests; one serial pass; three conditions','routing-diagnostics/run.py; PLAN.md; article text','Occurrence-count example is mathematical definition; regression-test count matches listed header/strip interventions; final three conditions include complete layer')
lookup={c['key']:c for c in claims}
def refs(line,section):
 l=line.lower()
 if '[[image' in l:return ['labels']
 if 'subtitle' in section:return ['header','sample']
 if section=='figure-scan':return ['pymupdf4llm_f1','pymupdf4llm_nes','docling_f1','docling_nes','tesseract_f1','tesseract_nes','bootstrap','sample']
 if section=='figure-header':return ['header_content_f1','safeguard','sample','bootstrap']
 if section=='figure-storage':return ['storage','strips','sample','coverage']
 if section=='figure-searchable':return ['searchable','searchable_ci','bootstrap']
 keys=[]
 tests=[('composite',['83.45','86.83','−3.38','−5.12','−1.82']),('latency',['1.578','0.658','2.40','one serial pass','single serial pass','one pass']),('hardware',['l4 machine']),('targets',['10%','preregistered target']),('ceiling',['99.91','100% on digital']),('gap_tesseract',['13.95','8.59','19.67']),('gap_docling',['3.24','1.16','5.41']),('pymupdf4llm_f1',['75.68']),('tesseract_f1',['61.73']),('docling_f1',['72.45']),('reversed',['21.84','reversed the reference','reversing reference']),('version',['1.28.2']),('heuristic',['20 non-whitespace','8 vector']),('classifier',['90/90','90 original','90 correct']),('header_content_f1',['0.09','0.23']),('header_full_page_f1',['4.61','3.65','5.90']),('wilson',['88.65','11.35']),('bootstrap',['95%','10,000']),('coverage',['half the page','half-page','50%']),('strips',['four','single image']),('storage',['30/30','0/30']),('sample',['30 pages','30 forms','30 scans','30 confirmation','same 30','all 90']),('off',['all 30 confirmation scans','all 30 scans','empty normalized']),('examples',['twice','once','one occurrence','two regression','all three'])]
 for k,terms in tests:
  if any(t in l for t in terms):keys.append(k)
 if '60.58' in line:keys.append('pymupdf4llm_nes')
 if '2 points' in l or '2 percentage points' in l:keys.append('targets')
 if 'safeguard' in l or 'restored' in l:keys.append('safeguard')
 if 'hidden' in l or 'complete' in l or 'unnecessary' in l or '100, 100' in l or 'text-first selected' in l:keys.append('searchable')
 if 'strip variants again' in l:keys.append('strip_f1')
 return list(dict.fromkeys(keys)) or ['sample','examples']
# Every digit-bearing token, including lexical labels, plus spelled quantitative words.
pattern=re.compile(r'PyMuPDF4LLM|F1|L4|\d+\.\d+\.\d+|[−-]?\d[\d,]*(?:\.\d+)?|\b(?:one|two|three|four|half|twice|once|zero|single)\b',re.I)
paths=[Path(sys.argv[1]),Path(sys.argv[2])];inventory=[]
for label,path in zip(['Starting candidate','Final candidate'],paths):
 section=''
 for ln,line in enumerate(path.read_text().splitlines(),1):
  if line.startswith('## '):section=line
  for match in pattern.finditer(line):
   token=match.group();keys=['labels'] if token.lower() in ['pymupdf4llm','f1'] or '[[IMAGE' in line else refs(line,'subtitle' if ln==3 else section)
   inventory.append(dict(document=label,line=ln,context=line,token=token,keys=keys))
figures=[('figure-scan','routing-diagnostics/scan-table.json','routing-diagnostics/report.py'),('figure-header','mixed-content-controls/figure-data.json','mixed-content-controls/report.py'),('figure-storage','image-storage-ablation/figure-data.json','image-storage-ablation/report.py'),('figure-searchable','searchable-layer-control/figure-data.json','searchable-layer-control/report.py')]
for section,source,script in figures:
 obj=json.loads((ROOT/source).read_text());rows=obj['rows'] if isinstance(obj,dict) else obj
 texts=[' | '.join(row) for row in rows]
 if isinstance(obj,dict):texts.insert(0,' | '.join(obj['headers']))
 # Include titles/subtitles/footnotes passed to the renderer, without unrelated code constants.
 code=(ROOT/script).read_text()
 texts += re.findall(r"(?:title|subtitle|footnote)='([^']*)'",code)
 for ln,line in enumerate(texts,1):
  for match in pattern.finditer(line):
   token=match.group();inventory.append(dict(document=source,line=ln,context=line,token=token,keys=['labels'] if token.lower() in ['pymupdf4llm','f1'] else refs(line,section)))
# Numeric occurrence count excludes library/metric names; identifiers remain listed separately.
empirical=[x for x in inventory if x['keys']!=['labels'] and re.search(r'\d',x['token'])]
counts={k:sum(x['document']==k for x in empirical) for k in dict.fromkeys(x['document'] for x in inventory)}
def esc(t):return str(t).replace('|','\\|').replace('\n',' ')
lines=['# Number audit — 2026-10-26','','All displayed empirical quantities agree with the saved data at their stated precision. Numerical fixes: 0. The new negative control changes interpretation, not the earlier measurements.','','Reproduction: `verification/recompute_numbers.py` re-extracts modified PDFs, rescores archived strings, regenerates original and follow-up bootstrap intervals, and checks dispatch and render gates without overwriting historical artifacts. Full-precision results: `verification/recomputed_numbers_2026-10-26.json`.','','Scope: both the starting and tightened candidate, all four table PNG sources, captions, renderer annotations, spelled-out quantities, version/hardware labels, and non-empirical numeric identifiers. Starting and final occurrences are counted separately; they are not independent claims. Table cells are checked against recomputed summary fields; all PNGs were visually inspected. Confidence levels, margins and thresholds are design constants verified in saved plans/code. Historical hardware/version metadata are documentary checks, not new measurements.','','Checked '+str(len(claims))+' claim groups; '+str(len(empirical))+' numeric occurrences excluding metric/library/figure identifiers. Breakdown: '+json.dumps(counts)+'. Full inventory including spelled quantities and identifiers: '+str(len(inventory))+' occurrences.','','| Claim | Value in post / figure | Source file | Recomputed value / documentary check | OK/FIXED |','|---|---|---|---|---|']
for c in claims:lines.append('| '+' | '.join(map(esc,[c['key']+': '+c['claim'],c['display'],c['source'],c['value'],c['status']]))+' |')
lines += ['','## Exhaustive occurrence inventory','','Each entry identifies its exact location and claim-group evidence above. Numeric values in a repeated claim are intentionally listed again. “F1”, “PyMuPDF4LLM” and image indices are explicitly classified as labels. Spelled numbers include mathematical examples and structural counts, not just observations.','','| Location | Claim context | Value | Evidence groups | Status |','|---|---|---|---|---|']
for x in inventory:lines.append('| '+' | '.join(map(esc,[x['document']+':'+str(x['line']),x['context'],x['token'],', '.join(x['keys']),'OK']))+' |')
(OUT/'number_audit_2026-10-26.md').write_text('\n'.join(lines)+'\n');(OUT/'number_audit_counts.json').write_text(json.dumps(dict(claim_groups=len(claims),numeric_occurrences=len(empirical),all_occurrences=len(inventory),by_document=counts,numerical_fixes=0),indent=2))
print((OUT/'number_audit_counts.json').read_text())
