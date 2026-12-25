# Mixed-content routing controls

Frozen design: the dated downstream-loss and image-coverage section of [PLAN.md](../PLAN.md).

This extends the completed `routing-diagnostics/` study. It measures actual embedded-text extraction on the same 30 original forms and their header-bearing copies, then tests a fixed image-first dispatch rule. These are constructed paired variants, not new independent documents. The reference either excludes the added header (original-content recovery) or includes it (whole-page recovery).

The safeguard sends pages to the scan branch when the largest clipped raster bounding box covers at least half the page. Otherwise it uses the previous text/drawing rule. Bounding-box coverage is not proof that an image contains text, nor that a hidden OCR layer is unusable. No repaired-router extraction accuracy or production error rate is claimed.

Run from repository root with Python, PyMuPDF, NumPy and RapidFuzz (the shared environment is sufficient):

```sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
python mixed-content-controls/run.py --pilot
python mixed-content-controls/run.py
python mixed-content-controls/report.py
```

Use a memory-limited CPU runner with a 3 GB limit for execution. Completed scoring outputs cannot be overwritten by this script. Pilot uses three excluded pilot scans; confirmation uses 90 original PDFs and the existing 30 header-bearing copies. Feature extraction is timed three times; these timings do not include OCR or model loading.

`confirm-scores.csv` saves page-level F1 and PDF hashes; `confirm-features.csv` saves measured features, dispatch labels and timings. Actual extracted strings live in `confirm/`. Summary files include bootstrap intervals, Wilson intervals, versions and measured runtime. The archived OCR comparison is descriptive and uses a different extraction environment. Figure generation reads saved summaries only.

## Results

The pilot took 0.10 seconds and peaked at 73.99 MiB process RSS. Confirmation took 0.63 seconds and peaked at 78.25 MiB. These costs reflect PDF feature inspection and embedded-text extraction, not OCR. Three passes over the 120 original/modified inputs took 0.252, 0.143 and 0.135 seconds.

On the 30 header-bearing forms, original-content F1 was 0.09% [0.00, 0.23]; whole-page F1 including the header was 4.61% [3.65, 5.90]. The image-first safeguard preserved 90/90 original labels and restored 30/30 modified scan labels, versus 0/30 for the text-first rule. All intervals and unrounded values are in `confirm-summary.json`. Both frozen criteria passed; this remains a constructed regression suite.
