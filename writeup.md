# PDF extraction routing: a fresh-data test

**Headline number: -3.38 percentage points** in composite accuracy for the fixed router versus the best single engine, PyMuPDF4LLM. Paired stratified bootstrap 95% CI: [-5.12, -1.82] percentage points.

**Verdicts: H1 DISPROVEN; H2 DISPROVEN.** These apply to the preregistered margins and this corpus. PyMuPDF4LLM tied or led all three type means; its adjusted maximum-deficit interval is [0, 0] pp in these bootstrap resamples.

**Plain-English takeaway:** The preselected router made these pages less accurate and slower to extract. PyMuPDF4LLM was the strongest single choice here, while a cheaper route for simple text and tables needs a new test.

The fixed router scored 83.45%, compared with 86.83% for PyMuPDF4LLM. Its warm latency was 1.578 seconds per page versus 0.658, so the expected combination of better accuracy and lower latency has verdict DISPROVEN.

| Engine | Digital NES | Table cell F1 | Scan NES | Composite [95% CI] | Warm s/page [95% CI] | Max sampled host RSS MiB |
|---|---:|---:|---:|---:|---:|---:|
| PyMuPDF | 100.00% | 99.91% | 0.00% | 66.64% [66.58, 66.67] | 0.018 [0.016, 0.020] | 62.8 |
| PyMuPDF4LLM | 100.00% | 99.91% | 60.58% | 86.83% [84.83, 88.83] | 0.658 [0.613, 0.703] | 981.1 |
| Docling | 99.89% | 99.91% | 54.41% | 84.74% [82.63, 86.80] | 3.558 [3.100, 4.036] | 3160.5 |
| Tesseract | 99.98% | 0.00% | 50.44% | 50.14% [48.26, 52.15] | 1.561 [1.492, 1.633] | 266.7 |
| Fixed router | 100.00% | 99.91% | 50.44% | 83.45% [81.57, 85.45] | 1.578 [1.429, 1.723] | See selected engines |

Composite is one third digital NES, one third table cell F1, one third scan NES. CIs are page-bootstrap percentile intervals, not uncertainty over hardware, seeds, datasets or software versions. 30 fresh pages/type, 90 confirmation pages total; 15 pilot pages excluded. Zero extraction errors across all 420 engine-page runs.

| Known type | Fixed choice | Accuracy [95% CI] | Warm s/page [95% CI] |
|---|---|---:|---:|
| digital | PyMuPDF | 100.00% [100.00, 100.00] | 0.011 [0.009, 0.012] |
| table | Docling | 99.91% [99.74, 100.00] | 2.561 [2.153, 2.950] |
| scan | Tesseract | 50.44% [44.80, 56.47] | 2.161 [1.976, 2.362] |

This is the preregistered policy, requiring known types with zero dispatch overhead. It is not a fitted automatic classifier. `scripts/route.py` implements it. The confirmation data must not be reused as a fresh validation set for a newly optimized policy.

A provisional policy derived from confirmation, choosing the fastest engine among exact accuracy ties, is below. These are descriptive same-data estimates, not a fresh test: observed composite 86.83%, latency 0.576 seconds/page. It does not replace the failed preregistered policy or change either verdict.

| Known type | Provisional choice | Observed accuracy | Warm s/page |
|---|---|---:|---:|
| digital | PyMuPDF | 100.00% | 0.011 |
| table | PyMuPDF | 99.91% | 0.042 |
| scan | PyMuPDF4LLM | 60.58% | 1.676 |

H2 accuracy gain: -3.38 pp, 95% CI [-5.12, -1.82] pp; required lower bound >2 pp. Fractional latency reduction: -139.83%, 95% CI [-165.66, -115.37]%; required lower bound >10%. Positive reduction means faster. The most accurate single engine is reselected in each bootstrap sample.

H1 uses each engine's maximum type-specific mean deficit. Simultaneous intervals are Bonferroni-adjusted 98.75% per-engine percentile intervals, with a 2 pp practical margin:

| Engine | Largest deficit (pp) | Adjusted CI (pp) |
|---|---:|---:|
| PyMuPDF | 60.58 | [52.82, 68.06] |
| PyMuPDF4LLM | 0.00 | [0.00, 0.00] |
| Docling | 6.17 | [1.69, 11.14] |
| Tesseract | 99.91 | [99.66, 100.00] |

H2 misses its preregistered target because the accuracy-gain interval stays below the required 2 percentage points and the latency-reduction interval stays below the required 10 percent.

The predictions and decision rules remain those committed in `4b59cf0`, before any confirmation. Source-selected routes were not replaced with confirmation winners.

Caveats: Digital text and table pages are controlled renders of independently labelled public HF content. Tables have regular borders, bounded text, at most 12 body rows and six columns; there are no merged cells, multipage layouts or chart tests. Exact cell multiset F1 ignores row/column position and spans; it is not TEDS. Tesseract returns flat text and therefore scores zero structured cell F1, even when it recovers table words. Table NES is also retained in the raw CSV. FUNSD annotation order is counted as truth, so scan NES penalizes reading-order disagreement as well as OCR errors. Two table cells containing literal escaped line-break sequences were split within long tokens by rendering; all three structured engines counted the resulting whitespace differences as exact-cell misses. Lost fields are exact normalized table cells for tables and token occurrences elsewhere; see `results/lost_fields.csv`, not a pooled field percentage.

Latency includes PDF rendering but excludes imports, initialization and model downloads; cold startup/warmup lines are in the logs. One serial pass, two-thread settings, one VM, no repeated timing trials. Memory is sampled process-tree host RSS; zero samples on fast pages are missing, and process lifetime high-water RSS is also saved. Device memory is separate in nvidia-smi logs. PyMuPDF4LLM 1.28.2 used RapidOCR, unlike the source's Tesseract-backed version. This experiment evaluates extraction, not RAG retrieval or answer correctness. No LLM was served: input tokens 0, output tokens 0.

The source [article](https://medium.com/@hraju115/i-benchmarked-8-pdf-extractors-on-27-documents-from-1-to-487-pages-806733045a20) motivated capability-based routing. Its [repository](https://github.com/hraju115/pdf-extraction-benchmark) text-normalization/edit scorer is reused unchanged with MIT attribution; its extractor-derived digital reference is not reused.

Timing: estimated 100 min; actual 62.64 min; NVIDIA L4; <=2.07 (conservative observed account-debit bound) CU.

Artifacts: `figures/accuracy_by_type.png`, `figures/accuracy_latency.png`, `figures/memory.png`, `figures/table.png`; `figures/colab_run.txt`; `results/raw_metrics.csv`; `results/summary.json`; `results/manifest.json`; `results/parsed_index.csv`. All 420 parsed text files and cell lists are under `results/parsed/` for downstream experiments such as my [RAG chunk-size test](https://github.com/nankris/rag-chunk-size-flip). Software and hardware evidence are retained. Reproduction: `scripts/README.md`.
