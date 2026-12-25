# Image storage changes PDF dispatch

This paired control extends the header intervention in `mixed-content-controls/`. The dated section in [PLAN.md](../PLAN.md) freezes the sample, thresholds, decision rules and construction correction.

Thirty existing confirmation forms are each stored as one raster image or four adjacent horizontal image strips, with the same visible text header. Source pixels are reconstructed exactly; paired PDFs render to identical pixel bytes at native raster resolution. Page units are aligned to source pixels and header coordinates scale with the page. These are constructed variants of existing forms, not new independent documents.

The existing largest-image rule detects 30/30 single-image scans but 0/30 strip variants. The image-union rule detects 30/30 in both conditions and retains all 90 original page labels. Detection intervals are 88.65–100% for 30/30 and 0–11.35% for 0/30 (Wilson 95%). Embedded-text extraction on either modified condition scores 0.0871% original-content word-occurrence F1 [0, 0.2300%], using 10,000 page-bootstrap draws. Both frozen criteria pass. Restored branch selection is not measured OCR quality or a production reliability estimate.

Corrected pilot: three excluded pages, 0.575 seconds, 121.39 MiB peak process RSS. Confirmation: 4.522 seconds, 104.26 MiB. Three feature passes over 150 inputs took 0.231, 0.200 and 0.192 seconds; these are not OCR timings. PyMuPDF version 1.28.2. All runs use at most two library threads and a memory-limited CPU runner.

## Reproduction

Dependencies: PyMuPDF 1.28.2, NumPy 2.5.4, RapidFuzz 3.14.6 and Pillow; reuse the original corpus and scorer. From the repository root, with a Python environment containing those dependencies:

```sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
python image-storage-ablation/run.py --pilot
python image-storage-ablation/run.py
python image-storage-ablation/report.py
```

Use a clean copy without generated output directories: the runner refuses to overwrite existing runs. `confirmation-raw.csv` retains features, all three timing passes, scores and PDF hashes. `confirmation/` contains paired PDFs and actual extracted text. `confirmation-summary.json` saves confidence intervals and per-pair rendering hashes. `figure-data.json` is the table source. Geometry checks cover overlapping rectangles, so coverage does not double-count shared area.

The initial `pilot/` passed but `confirm/` stopped at the first rendering-integrity check because fractional placement changed rasterization at strip boundaries. Those artifacts are retained, not scored. `pilot-aligned/` and `confirmation/` use integer-aligned page coordinates; all 30 confirmation pairs pass. See the construction correction in PLAN.md and the issue record.

Image union is still only a heuristic: decorative images, vector-only scans, usable OCR layers and image text covering less than half a page remain outside the demonstrated fix. No GPU is needed for this control.
