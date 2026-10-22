"""Render the write-up and article from saved, confirm-only statistics."""
import json,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
s=json.loads((R/'results/summary.json').read_text())
names={'pymupdf':'PyMuPDF','pymupdf4llm':'PyMuPDF4LLM','docling':'Docling','tesseract':'Tesseract'}
pct=lambda x:f'{100*x:.2f}%'
ci=lambda x:f'[{100*x[0]:.2f}, {100*x[1]:.2f}]'
best=names[s['best_single']];gain=100*s['accuracy_gain'];speed=100*s['latency_reduction'];headline=f'{gain:+.2f} percentage points'
failure_reasons=[]
if s['accuracy_gain_ci'][1]<.02: failure_reasons.append('the accuracy-gain interval stays below the required 2 percentage points')
if s['latency_reduction_ci'][1]<.10: failure_reasons.append('the latency-reduction interval stays below the required 10 percent')
reason=('H2 misses its preregistered target because '+ ' and '.join(failure_reasons)+'.') if failure_reasons else 'The H2 verdict follows the joint preregistered accuracy and latency rule.'
timing=json.loads((R/'results/timing.json').read_text())
time_line=f"Timing: estimated {timing['estimated_minutes']} min; actual {timing.get('actual_minutes','pending')} min; NVIDIA L4; {timing.get('CU_report','pending')} CU."
rows=['| Engine | Digital NES | Table cell F1 | Scan NES | Composite [95% CI] | Warm s/page [95% CI] | Max sampled host RSS MiB |','|---|---:|---:|---:|---:|---:|---:|']
for e in s['engines']:
 rows.append(f"| {names[e['engine']]} | {pct(e['digital'])} | {pct(e['table'])} | {pct(e['scan'])} | {pct(e['accuracy'])} {ci(e['accuracy_ci'])} | {e['latency_s']:.3f} [{e['latency_ci'][0]:.3f}, {e['latency_ci'][1]:.3f}] | {e['peak_rss_mb']:.1f} |")
rows.append(f"| Fixed router | {pct(s['routing_policy'][0]['accuracy'])} | {pct(s['routing_policy'][1]['accuracy'])} | {pct(s['routing_policy'][2]['accuracy'])} | {pct(s['router_accuracy'])} {ci(s['router_accuracy_ci'])} | {s['router_latency_s']:.3f} [{s['router_latency_ci'][0]:.3f}, {s['router_latency_ci'][1]:.3f}] | See selected engines |")
table='\n'.join(rows)
policy='| Known type | Fixed choice | Accuracy [95% CI] | Warm s/page [95% CI] |\n|---|---|---:|---:|\n'+'\n'.join(f"| {p['type']} | {names[p['engine']]} | {pct(p['accuracy'])} {ci(p['accuracy_ci'])} | {p['latency_s']:.3f} [{p['latency_ci'][0]:.3f}, {p['latency_ci'][1]:.3f}] |" for p in s['routing_policy'])
provisional_table='| Known type | Provisional choice | Observed accuracy | Warm s/page |\n|---|---|---:|---:|\n'+'\n'.join(f"| {p['type']} | {names[p['engine']]} | {pct(p['accuracy'])} | {p['latency_s']:.3f} |" for p in s['provisional_policy'])
h1rows='\n'.join(f"| {names[e]} | {100*s['H1_deficits'][i]:.2f} | [{100*s['H1_adjusted_ci'][0][i]:.2f}, {100*s['H1_adjusted_ci'][1][i]:.2f}] |" for i,e in enumerate(names))
text=f'''# PDF extraction routing: a fresh-data test

**Headline number: {headline}** in composite accuracy for the fixed router versus the best single engine, {best}. Paired stratified bootstrap 95% CI: {ci(s['accuracy_gain_ci'])} percentage points.

**Verdicts: H1 {s['H1']}; H2 {s['H2']}.** These apply to the preregistered margins and this corpus. PyMuPDF4LLM tied or led all three type means; its adjusted maximum-deficit interval is [0, 0] pp in these bootstrap resamples.\n\n**Plain-English takeaway:** The preselected router made these pages less accurate and slower to extract. PyMuPDF4LLM was the strongest single choice here, while a cheaper route for simple text and tables needs a new test.

The fixed router scored {pct(s['router_accuracy'])}, compared with {pct(s['best_single_accuracy'])} for {best}. Its warm latency was {s['router_latency_s']:.3f} seconds per page versus {s['best_single_latency_s']:.3f}, so the expected combination of better accuracy and lower latency has verdict {s['H2']}.

{table}

Composite is one third digital NES, one third table cell F1, one third scan NES. CIs are page-bootstrap percentile intervals, not uncertainty over hardware, seeds, datasets or software versions. 30 fresh pages/type, 90 confirmation pages total; 15 pilot pages excluded. Zero extraction errors across all 420 engine-page runs.

{policy}

This is the preregistered policy, requiring known types with zero dispatch overhead. It is not a fitted automatic classifier. `scripts/route.py` implements it. The confirmation data must not be reused as a fresh validation set for a newly optimized policy.

A provisional policy derived from confirmation, choosing the fastest engine among exact accuracy ties, is below. These are descriptive same-data estimates, not a fresh test: observed composite {pct(s['provisional_accuracy'])}, latency {s['provisional_latency_s']:.3f} seconds/page. It does not replace the failed preregistered policy or change either verdict.\n\n{provisional_table}\n\nH2 accuracy gain: {gain:+.2f} pp, 95% CI {ci(s['accuracy_gain_ci'])} pp; required lower bound >2 pp. Fractional latency reduction: {speed:+.2f}%, 95% CI {ci(s['latency_reduction_ci'])}%; required lower bound >10%. Positive reduction means faster. The most accurate single engine is reselected in each bootstrap sample.

H1 uses each engine's maximum type-specific mean deficit. Simultaneous intervals are Bonferroni-adjusted 98.75% per-engine percentile intervals, with a 2 pp practical margin:

| Engine | Largest deficit (pp) | Adjusted CI (pp) |
|---|---:|---:|
{h1rows}

{reason}

The predictions and decision rules remain those committed in `4b59cf0`, before any confirmation. Source-selected routes were not replaced with confirmation winners.

Caveats: Digital text and table pages are controlled renders of independently labelled public HF content. Tables have regular borders, bounded text, at most 12 body rows and six columns; there are no merged cells, multipage layouts or chart tests. Exact cell multiset F1 ignores row/column position and spans; it is not TEDS. Tesseract returns flat text and therefore scores zero structured cell F1, even when it recovers table words. Table NES is also retained in the raw CSV. FUNSD annotation order is counted as truth, so scan NES penalizes reading-order disagreement as well as OCR errors. Two table cells containing literal escaped line-break sequences were split within long tokens by rendering; all three structured engines counted the resulting whitespace differences as exact-cell misses. Lost fields are exact normalized table cells for tables and token occurrences elsewhere; see `results/lost_fields.csv`, not a pooled field percentage.

Latency includes PDF rendering but excludes imports, initialization and model downloads; cold startup/warmup lines are in the logs. One serial pass, two-thread settings, one VM, no repeated timing trials. Memory is sampled process-tree host RSS; zero samples on fast pages are missing, and process lifetime high-water RSS is also saved. Device memory is separate in nvidia-smi logs. PyMuPDF4LLM 1.28.2 used RapidOCR, unlike the source's Tesseract-backed version. This experiment evaluates extraction, not RAG retrieval or answer correctness. No LLM was served: input tokens 0, output tokens 0.

The source [article](https://medium.com/@hraju115/i-benchmarked-8-pdf-extractors-on-27-documents-from-1-to-487-pages-806733045a20) motivated capability-based routing. Its [repository](https://github.com/hraju115/pdf-extraction-benchmark) text-normalization/edit scorer is reused unchanged with MIT attribution; its extractor-derived digital reference is not reused.

{time_line}

Artifacts: `figures/accuracy_by_type.png`, `figures/accuracy_latency.png`, `figures/memory.png`, `figures/table.png`; `figures/colab_run.txt`; `results/raw_metrics.csv`; `results/summary.json`; `results/manifest.json`; `results/parsed_index.csv`. All 420 parsed text files and cell lists are under `results/parsed/` for downstream experiments such as my [RAG chunk-size test](https://github.com/nankris/rag-chunk-size-flip). Software and hardware evidence are retained. Reproduction: `scripts/README.md`.
'''
(R/'writeup.md').write_text(text)
blog=f'''# I tested a PDF router on fresh pages. Here is what survived.

A PDF pipeline makes an early decision with consequences for every later step: which extractor gets to read the file? A fast text reader can miss a scan completely. An OCR engine can recover the words while giving you no usable table structure. A layout model can cost more time and memory than a simple page needs.

That makes routing sound obvious. Send ordinary text to a lightweight reader, tables to a layout model, and scans to OCR. I wanted to test whether that reasonable engineering story actually produced a better result on pages it had not seen.

This experiment builds on [Harshith Raju's PDF extractor benchmark](https://medium.com/@hraju115/i-benchmarked-8-pdf-extractors-on-27-documents-from-1-to-487-pages-806733045a20) and its [public code](https://github.com/hraju115/pdf-extraction-benchmark). The useful starting point was its account of complementary capabilities and benchmark mistakes. I reused its text scorer, but built a separate corpus with independent labels.

My headline is **{headline}**: the fixed router's change in composite accuracy against {best}, the best single engine in this test. The paired bootstrap 95% interval was {ci(s['accuracy_gain_ci'])} percentage points. That is the measured outcome, including the sign, rather than the improvement I hoped to announce.

![Main results](figures/table.png)

Before confirmation, I committed two predictions. First, no engine would stay within two percentage points of the best result on every document type. Second, a fixed router would improve mean accuracy by more than two points while reducing mean extraction latency by more than ten percent against the most accurate single engine.

Those margins had an engineering purpose. A new dispatch path adds maintenance and operational complexity. A tiny numerical improvement would not be enough reason to adopt it. The source motivated the direction of the predictions; it did not justify pretending I knew an exact effect size on a new corpus.

The four contestants were PyMuPDF, PyMuPDF4LLM, Docling, and Tesseract through pdf2image. All confirmation runs used the same NVIDIA L4 Colab VM, serially. Docling used GPU layout and table models. OCR and rendering still involved CPU work. There was no paid parsing service and no language model.

I used five pilot pages per type to check the machinery, then thirty fresh confirmation pages per type. The dataset families changed between pilot and confirmation: AG News became DBpedia for digital text, WikiSQL became WikiTableQuestions for tables, and generated scan controls became real FUNSD scans. The pilot never entered the final confidence intervals.

The digital PDFs were generated from known source strings. That avoids grading a reader against its own output. The tables were also controlled renders, with their displayed cells retained as the answer key. The scans came from public form images and their transcriptions. All inputs came through public Hugging Face datasets.

That design buys independent labels, but it limits the claim. These are single pages, and the generated tables are regular grids. Long annual reports, merged cells, rotated tables, mixed pages and charts need their own tests. Thirty pages per type can expose large differences; it cannot settle every small ranking.

![Accuracy by document type](figures/accuracy_by_type.png)

I scored text and scans with normalized edit similarity. I scored tables with exact normalized cell F1, treating cells as a multiset. The overall number gives each type equal weight. It combines two different measures deliberately, so it should not be read as a universal percentage of all PDF information recovered.

There is an especially important detail in the table column. Tesseract produces flat text in this setup. It therefore receives zero structured cell F1, even when its output contains table words. Conversely, matching cell contents does not prove that an engine preserved their coordinates or merged-cell relationships. This score is not a substitute for a structure-sensitive metric such as TEDS.

The fixed policy stayed unchanged: PyMuPDF for digital text, Docling for tables, Tesseract for scans. Its composite score was {pct(s['router_accuracy'])}, against {pct(s['best_single_accuracy'])} for {best}. The first prediction received verdict {s['H1']}. The joint accuracy-and-speed prediction received verdict {s['H2']} under the committed decision rules.

{reason}

The reason is visible in the type breakdown. PyMuPDF4LLM tied the leaders on digital text and regular tables, then led scans at 60.6% normalized edit similarity, against 54.4% for Docling and 50.4% for Tesseract. Sending regular tables to Docling added warm time without improving cell recovery. The source's OCR ranking did not transfer to these forms. Even the leading scan result leaves plenty of extraction errors: PyMuPDF4LLM missed 1,299 of 4,772 reference token occurrences.\n\nI did not replace the route choices with whichever engines looked best on confirmation. Doing that would turn the test pages into training data for the policy. Any improved mapping suggested by these results needs a new validation set before it earns a confirmatory claim.

![Accuracy and extraction latency](figures/accuracy_latency.png)

The router averaged {s['router_latency_s']:.3f} seconds per page, versus {s['best_single_latency_s']:.3f} for {best}. Its fractional latency reduction was {speed:+.2f}%, with a 95% interval of {ci(s['latency_reduction_ci'])}%. A negative reduction means the router was slower. These are warm extraction times, including rendering but excluding model loading and downloads.

I used ten thousand paired bootstrap resamples, keeping the three types separate and reselecting the best single engine in each sample. The intervals describe variability among these pages. They do not cover changes in machine load, software versions, production document mix or annotation style. I ran one timing pass, not a hardware speed study.

The real forms add another qualification. Their transcription order is part of the reference. If an extractor reads the correct words in a different order, edit similarity still penalizes it. Lost-token counts are saved separately, so a later inspection can distinguish missing content from some ordering disagreements without changing this experiment's score.

![Host memory](figures/memory.png)

The run also exposed a measurement limit worth preserving. A 25 millisecond memory sampler missed some extremely fast PyMuPDF pages. Those readings are marked missing, not interpreted as zero memory. Process high-water readings remain available, and the chart reports maximum observed host memory separately from GPU evidence.

Version details mattered too. This PyMuPDF4LLM installation logged RapidOCR, while the source described a Tesseract-backed version. A product name alone does not fully specify an extraction pipeline. The resolved dependencies, raw outputs, initialization logs and hardware evidence are saved alongside the results.

The policy also assumes somebody already knows the page type. No classifier was timed, and no classification mistakes were injected. Even a successful result here would be an upper bound on a deployed router with those additional costs.

The provisional mapping suggested by these pages is PyMuPDF for digital text and regular tables, and PyMuPDF4LLM for scans. It matches the observed best-single composite and saves some warm time by using the lightweight reader where accuracy ties. That mapping was selected after seeing confirmation results. It is a candidate for a new test, not evidence that the original routing prediction succeeded.\n\nMy practical takeaway is to validate extraction choices against the information your application needs. Keep independent labels, freeze the policy before testing it, and preserve the misses alongside the wins. All parsed text and cell outputs are retained so that the downstream consequences can be tested directly.

{time_line}
'''
assert '—' not in blog
words=len(blog.split());assert 900<=words<=1300,words
(R/'blog.md').write_text(blog)
print('Blog words:',words)
