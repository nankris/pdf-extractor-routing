# Complete hidden-text negative control

Question: does image coverage distinguish OCR need from the presence of a scan image?
Frozen decision rules and construction amendment: PLAN.md, dated 2026-10-26.

All 30 original confirmation scans received invisible normalized human transcriptions at fixed 4-point size. The layer is an idealized complete reference, not generated OCR or a field-aligned annotation. Every final PDF passed exact normalized extracted-text equality and unchanged pixel rendering against its source. The existing three dispatch rules were then evaluated unchanged.

Results: embedded-text word-occurrence F1 = 1.0 [1.0, 1.0]. Both coverage rules selected the scan branch unnecessarily on 30/30 pages (Wilson 95% CI 88.65–100%); text-first did so on 0/30 (0–11.35%). Coverage is not sufficient to establish OCR need. This does not measure real-world prevalence, downstream OCR quality, or latency cost.

Artifacts: confirmation-unicode/ contains PDFs and actual extracted strings; confirmation-unicode-raw.csv contains page-level gates, hashes, features, scores and dispatch decisions; confirmation-unicode-summary.json contains counts, intervals and resources. Three excluded pilot pages are in pilot-unicode/. The original pilot/ and incomplete confirmation/ remain preserved: built-in Helvetica replaced a checkbox character and the exact-text construction gate stopped scoring. Embedding DejaVu Sans corrected construction without excluding pages or changing endpoints.

Final confirmation: 1.141 s, peak process RSS 229.21 MiB; corrected pilot: 0.153 s, 107.71 MiB. Two CPU threads, no OCR model invocation. Run through the memory-limited CPU wrapper. To reproduce, copy run.py into a fresh sibling result folder (its parent must remain the repository), then run:

```sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
python <fresh-folder>/run.py --pilot
python <fresh-folder>/run.py
```

Requires PyMuPDF, NumPy, Pillow, rapidfuzz and /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf. Completed output folders are never overwritten. Bootstrap: 10,000 draws, seed 20261026; degenerate F1 interval follows from the deliberate construction gate. No fresh-document generalization is claimed.
