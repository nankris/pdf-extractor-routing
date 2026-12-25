# PDF extraction and routing

## Question and preregistration (before any extraction)
Can a fixed document-type router improve accuracy and latency over one universal extractor?
Source: https://medium.com/@hraju115/i-benchmarked-8-pdf-extractors-on-27-documents-from-1-to-487-pages-806733045a20 and https://github.com/hraju115/pdf-extraction-benchmark . The source reports complementary strengths in table structure and scan OCR, warns about extractor-derived text references, and describes an oracle-type router. Those qualitative findings motivate this replication; its numerical results are NOT our results.

Hypotheses, unchanged after observing data:
- H1: No single engine is within 2 percentage points of the best engine on all three types. For each engine calculate its largest type-specific accuracy deficit to the best type mean. PROVEN if simultaneous 95% lower bounds on all four deficits exceed .02; DISPROVEN if any simultaneous upper bound is at most .02; otherwise INCONCLUSIVE. Use Bonferroni two-sided 98.75% intervals for four deficits.
- H2: Fixed router (digital -> PyMuPDF, tables -> Docling, scans -> Tesseract) improves equal-type mean accuracy by >.02 and lowers mean warm latency by >10% versus the highest-accuracy single engine. PROVEN only if paired stratified bootstrap 95% intervals wholly exceed both margins; DISPROVEN if either upper bound is below its margin; otherwise INCONCLUSIVE. Reselect the highest-accuracy single engine in each resample. The margins demand a useful accuracy gain and enough speed to justify dispatch complexity, rather than statistically detecting negligible differences.

## Setup fixed in advance
Four engines: PyMuPDF; PyMuPDF4LLM; Docling with GPU layout/table models and RapidOCR; Tesseract via pdf2image at 300 dpi, English, psm 3. Same Colab L4 VM, serial runs, two threads. Actual installed versions and GPU evidence saved. No LLM or paid API; served-model token counts: 0, because none is served.

Public Hugging Face data only. Pilot: 5 AG News passages as digital pages, 5 additional AG News passages as image-only scan controls, 5 WikiSQL tables. Confirm: 30 DBpedia passages, 30 distinct WikiTableQuestions table IDs, 30 FUNSD test scans. Pilot and confirmation therefore use different datasets. Pilot tests plumbing only; the router is source-selected and fixed above. Confirm item IDs, independent ground truth, PDFs and hashes are retained. Deterministic dataset order, no accuracy-based exclusions. Tables are controlled PDF renders of up to the first 12 rows and 6 columns, with cell text bounded for legibility; truth describes exactly the rendered cells. Digital text is rendered from source strings. FUNSD images are wrapped as image-only PDFs without adding a text layer. This is a controlled benchmark, not a representative sample of all production PDFs. No charts: no independent chart ground truth in the chosen datasets.

Sample size: 30 fresh pages per type (90 total), plus 15 pilot pages. This budget targets the source's large type differences, not sub-percentage effects. At n=30/type, modest effects may remain inconclusive; no claim of 80% power for 2 pp. No optional stopping or sample additions after observing accuracy. Engine failure/timeout (120 seconds per page) receives zero accuracy and latency 120 seconds; keep error logs. Infrastructure/setup failures may be repaired, with deviations logged.

## Metrics and inference
Per page normalized edit similarity (NES), using the source repository's Unicode/Markdown-normalized edit metric, against independent source strings. FUNSD transcription order is preserved; reading-order differences count as errors. Table accuracy is multiset exact-normalized cell F1 from extracted structured table cells (no structure -> zero); this measures cell content recovery, not TEDS or correct cell coordinates. Lost fields: count of nonempty truth cells not recovered for tables, whitespace-delimited reference token occurrences missing for text/scans. Retain counts and denominator. Main accuracy is NES for digital/scans and cell F1 for tables; equal type weight means this is an explicit composite, not a universal text metric.

Latency: elapsed extraction including per-page rendering, excluding imports/model startup; separately retain cold startup. Memory: sampled process-tree RSS peak, plus process high-water RSS; model/device allocation saved where available. Models persist within each engine worker; pages run serially. Router uses known true types and has zero measured dispatch overhead. An automatic type classifier and classification errors are out of scope.

Bootstrap: 10,000 paired page resamples within each type, seed 131. Report mean 95% percentile CIs, H1 adjusted intervals above, H2 paired differences and fractional latency reduction. Only confirmatory pages enter verdicts. Pilot and confirm outputs stored separately; resume by per-engine/per-page result files.

## Reproduction and deliverables
Source repository cloned inside this folder; reuse its text scoring module (copy with provenance) rather than its corpus, because its clean-text reference is extractor-derived and it lacks 30 independent scan/table items. Scripts, raw results, parsed text, manifest, logs, PNG figures, table image, write-up and article retained.

## Timing and resources
Timing: estimated 100 minutes; actual 62.64 minutes; NVIDIA L4; <=2.07 CU conservative observed account-debit bound (cap 6). Initial balance 133.25, final 131.18 CU. Exact experiment billing is unavailable on the shared Colab account; lifecycle duration at 1.54 CU/hour estimates <=1.48 CU for this experiment, conservatively bounding the old allocation by its pruning time. See results/timing.json and retained usage logs. The Colab session was stopped explicitly.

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

## Follow-up audits (CPU, saved corpus)

These audits re-score and stress-test the saved run. They do not change the preregistered verdicts (H1 DISPROVEN, H2 DISPROVEN). The frozen rules are in [PLAN.md](PLAN.md).

- [routing-diagnostics/](routing-diagnostics/): scan metric and OCR controls, plus a text-layer classifier counterexample.
- [mixed-content-controls/](mixed-content-controls/): mixed-content dispatch loss, where a text header changed routing.
- [image-storage-ablation/](image-storage-ablation/): pixel-identical pages dispatched differently depending on image storage.
- [searchable-layer-control/](searchable-layer-control/): hidden-text negative control; image coverage does not establish OCR need.
- [verification/](verification/): number audit tracing reported values to saved outputs.
- [issues-found/](issues-found/): issues 03-09 from these audits.
