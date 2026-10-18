# Experiment 131: PDF extraction and routing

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
Source repository cloned inside this folder; reuse its text scoring module (copy with provenance) rather than its corpus, because its clean-text reference is extractor-derived and it lacks 30 independent scan/table items. Scripts, raw results, parsed text, manifest, logs, PNG figures, table image, writeup and blog retained. Never push.

## Timing and resources
Timing: estimated 100 minutes (setup 25, GPU run 45, evaluation 10, writeup 20); actual pending. GPU: L4 requested. CU cap 6; initial account balance 133.25 CU. See results/timing.json and results/usage logs for final resource accounting.
