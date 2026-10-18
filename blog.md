# I tested a PDF router on fresh pages. Here is what survived.

A PDF pipeline makes an early decision with consequences for every later step: which extractor gets to read the file? A fast text reader can miss a scan completely. An OCR engine can recover the words while giving you no usable table structure. A layout model can cost more time and memory than a simple page needs.

That makes routing sound obvious. Send ordinary text to a lightweight reader, tables to a layout model, and scans to OCR. I wanted to test whether that reasonable engineering story actually produced a better result on pages it had not seen.

This experiment builds on [Harshith Raju's PDF extractor benchmark](https://medium.com/@hraju115/i-benchmarked-8-pdf-extractors-on-27-documents-from-1-to-487-pages-806733045a20) and its [public code](https://github.com/hraju115/pdf-extraction-benchmark). The useful starting point was its account of complementary capabilities and benchmark mistakes. I reused its text scorer, but built a separate corpus with independent labels.

My headline is **-3.38 percentage points**: the fixed router's change in composite accuracy against PyMuPDF4LLM, the best single engine in this test. The paired bootstrap 95% interval was [-5.12, -1.82] percentage points. That is the measured outcome, including the sign, rather than the improvement I hoped to announce.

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

The fixed policy stayed unchanged: PyMuPDF for digital text, Docling for tables, Tesseract for scans. Its composite score was 83.45%, against 86.83% for PyMuPDF4LLM. The first prediction received verdict DISPROVEN. The joint accuracy-and-speed prediction received verdict DISPROVEN under the committed decision rules.

H2 misses its preregistered target because the accuracy-gain interval stays below the required 2 percentage points and the latency-reduction interval stays below the required 10 percent.

The reason is visible in the type breakdown. PyMuPDF4LLM tied the leaders on digital text and regular tables, then led scans at 60.6% normalized edit similarity, against 54.4% for Docling and 50.4% for Tesseract. Sending regular tables to Docling added warm time without improving cell recovery. The source's OCR ranking did not transfer to these forms. Even the leading scan result leaves plenty of extraction errors: PyMuPDF4LLM missed 1,299 of 4,772 reference token occurrences.

I did not replace the route choices with whichever engines looked best on confirmation. Doing that would turn the test pages into training data for the policy. Any improved mapping suggested by these results needs a new validation set before it earns a confirmatory claim.

![Accuracy and extraction latency](figures/accuracy_latency.png)

The router averaged 1.578 seconds per page, versus 0.658 for PyMuPDF4LLM. Its fractional latency reduction was -139.83%, with a 95% interval of [-165.66, -115.37]%. A negative reduction means the router was slower. These are warm extraction times, including rendering but excluding model loading and downloads.

I used ten thousand paired bootstrap resamples, keeping the three types separate and reselecting the best single engine in each sample. The intervals describe variability among these pages. They do not cover changes in machine load, software versions, production document mix or annotation style. I ran one timing pass, not a hardware speed study.

The real forms add another qualification. Their transcription order is part of the reference. If an extractor reads the correct words in a different order, edit similarity still penalizes it. Lost-token counts are saved separately, so a later inspection can distinguish missing content from some ordering disagreements without changing this experiment's score.

![Host memory](figures/memory.png)

The run also exposed a measurement limit worth preserving. A 25 millisecond memory sampler missed some extremely fast PyMuPDF pages. Those readings are marked missing, not interpreted as zero memory. Process high-water readings remain available, and the chart reports maximum observed host memory separately from GPU evidence.

Version details mattered too. This PyMuPDF4LLM installation logged RapidOCR, while the source described a Tesseract-backed version. A product name alone does not fully specify an extraction pipeline. The resolved dependencies, raw outputs, initialization logs and hardware evidence are saved alongside the results.

The policy also assumes somebody already knows the page type. No classifier was timed, and no classification mistakes were injected. Even a successful result here would be an upper bound on a deployed router with those additional costs.

The provisional mapping suggested by these pages is PyMuPDF for digital text and regular tables, and PyMuPDF4LLM for scans. It matches the observed best-single composite and saves some warm time by using the lightweight reader where accuracy ties. That mapping was selected after seeing confirmation results. It is a candidate for a new test, not evidence that the original routing prediction succeeded.

My practical takeaway is to validate extraction choices against the information your application needs. Keep independent labels, freeze the policy before testing it, and preserve the misses alongside the wins. All parsed text and cell outputs are retained for the next experiment, where the consequences downstream can be tested directly.

Timing: estimated 100 min; actual 62.64 min; NVIDIA L4; <=2.07 (conservative observed account-debit bound) CU.
