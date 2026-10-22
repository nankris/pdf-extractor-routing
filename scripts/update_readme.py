import json,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
s=json.loads((R/'results/summary.json').read_text());t=json.loads((R/'results/timing.json').read_text());p=R/'README.md';text=p.read_text().split('\n## Final results')[0]
old='Timing: estimated 100 minutes (setup 25, GPU run 45, evaluation 10, writeup 20); actual pending. GPU: L4 requested. CU cap 6; initial account balance 133.25 CU. See results/timing.json and results/usage logs for final resource accounting.'
new=f"Timing: estimated 100 minutes; actual {t['actual_minutes']} minutes; NVIDIA L4; <=2.07 CU conservative observed account-debit bound (cap 6). Initial balance 133.25, final 131.18 CU. Exact experiment billing is unavailable on the shared Colab account; lifecycle duration at 1.54 CU/hour estimates <=1.48 CU for this experiment, conservatively bounding the old allocation by its pruning time. See results/timing.json and retained usage logs. The Colab session was stopped explicitly."
text=re.sub(r'^Timing: estimated 100 minutes.*$',new,text,flags=re.MULTILINE)
text+='''
## Final results (preregistration above preserved)

**H1 DISPROVEN; H2 DISPROVEN. Headline: the fixed router lost 3.38 percentage points** versus PyMuPDF4LLM alone (95% paired bootstrap CI -5.12 to -1.82 pp). Router accuracy 83.45% [81.57, 85.45], versus 86.83% [84.83, 88.83]. Router warm latency 1.578 s/page versus 0.658, or 2.40 times as long; fractional latency reduction -139.83% [ -165.66, -115.37 ].

PyMuPDF4LLM tied or led the three type means: digital NES 100%, table cell F1 99.91%, scan NES 60.58%. Docling scan NES was 54.41%; Tesseract 50.44%. Both preregistered predictions missed, without changing the hypotheses or the router after seeing confirmation. All 420 engine-page runs completed with zero recorded extraction errors. Audit: 105 unique independently labelled pages, 360 fresh confirmation outputs, 60 pilot outputs, PDF hashes verified.

| Page type | Preregistered route (tested and failed overall) | Provisional route from confirmation | Observed provisional accuracy | Warm s/page |
|---|---|---|---:|---:|
| Digital text | PyMuPDF | PyMuPDF | 100% NES | 0.011 |
| Regular born-digital grid tables | Docling | PyMuPDF | 99.91% cell F1 | 0.042 |
| FUNSD scans | Tesseract | PyMuPDF4LLM | 60.58% NES | 1.676 |

The provisional policy was selected on confirmation using highest mean accuracy, with fastest engine breaking exact ties. It requires a fresh validation set and is not evidence for H2. It assumes known page types. It does not generalize to complex/merged tables, mixed pages, long documents or charts. The fixed policy and provisional mapping are both retained in scripts/route.py.

Main reports: [writeup.md](writeup.md), [blog.md](blog.md). Figures: [main table](figures/table.png), [accuracy](figures/accuracy_by_type.png), [accuracy/latency](figures/accuracy_latency.png), [host memory](figures/memory.png), [run evidence](figures/colab_run.txt).

Raw per-page metrics: results/raw_metrics.csv and results/records/. Bootstrap results: results/summary.json. Lost fields: results/lost_fields.csv. For downstream work (for example my [RAG chunk-size test](https://github.com/nankris/rag-chunk-size-flip)), use results/parsed_index.csv and the 420 text files plus 420 cell lists under results/parsed/. Manifest contains source dataset/IDs, transformed truth, PDFs and hashes. No LLM used; served-model input/output tokens both zero.

Important measurement limits: FUNSD reference order affects NES. Table cell F1 ignores positions/spans; Tesseract flat text receives zero structured cell F1 while its table NES is still saved. Two long escaped-sequence cells have wrapping-related exact-match misses shared by the structured engines. Some 25 ms memory samples missed very fast PyMuPDF pages: zero samples are flagged missing, not zero usage. All process high-water readings are retained. Memory chart is sampled host RSS, separate from device memory. Warm timings exclude startup and use one serial pass. See results/deviations.md for transport recovery and the RapidOCR version difference.

Reproduce with scripts/README.md. Preregistration commit 4b59cf0 predates extraction; latency-instrumentation correction c4d6b65 predates confirmation. Source metric provenance and MIT attribution are in results/source_provenance.json and scripts/SOURCE_LICENSE. The original allocation was lost before resume; the saved pilot was recovered and the fresh confirmation ran as one detached VM job, with checkpoints copied back repeatedly. Approximate stage timing includes the interruption/recovery, so wall time is longer than active extraction.
'''
p.write_text(text)
