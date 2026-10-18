"""Audit completeness, data split separation, hashes and parsed-output provenance."""
import json,hashlib,collections
from pathlib import Path
root=Path(__file__).resolve().parent.parent
manifest=json.loads((root/'results/manifest.json').read_text())
assert len(manifest)==105
assert collections.Counter((x['split'],x['type']) for x in manifest)=={(s,t):n for s,n in [('pilot',5),('confirm',30)] for t in ['digital','table','scan']}
assert len({(x['source'],str(x['source_id'])) for x in manifest})==105
for x in manifest:
 assert hashlib.sha256((root/x['pdf']).read_bytes()).hexdigest()==x['sha256']
 assert x['truth'].strip()
for engine in ['pymupdf','pymupdf4llm','docling','tesseract']:
 for x in manifest:
  key=engine+'_'+x['id']
  r=json.loads((root/'results/records'/f'{key}.json').read_text())
  assert 0<=r['accuracy']<=1 and r['latency_s']>=0
  assert (root/'results/parsed'/f'{key}.txt').exists()
  assert (root/'results/parsed'/f'{key}.cells.json').exists()
print('PASS: 105 unique labelled pages; all PDF hashes match; 420 engine-page records and parsed text/cells present.')
