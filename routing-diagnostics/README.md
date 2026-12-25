# PDF routing diagnostics

Frozen hypotheses and decision rules: [PLAN.md](../PLAN.md). This is a follow-up on the saved corpus, not an independent validation set.

Run from the repository root using Python with PyMuPDF 1.28.2, PyMuPDF4LLM 1.28.2, PyMuPDF Layout 1.28.2, RapidFuzz 3.14.6 and NumPy. The resolved versions are saved in `summary.json`.

```sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
python routing-diagnostics/run.py --pilot
python routing-diagnostics/run.py
```

Use a memory-limited CPU runner for extraction; the intended limit is 3 GB and two threads. The pilot uses three excluded pilot scans. Main analysis uses all 30 confirmation scans and all 90 confirmation PDFs. Existing `results/` files are read only. Output files are deterministic except timing and PDF creation metadata. To repeat without overwriting a completed diagnostic run, copy the script into a new sibling folder before executing it.

Artifacts:
- `scan_metrics.csv`: page-level word-occurrence precision/recall/F1, original edit similarity and reversed-reference edit similarity.
- `classifier.csv`: PDF features, predicted type and elapsed time for each of three serial passes.
- `replay.csv`: original engine scores selected by measured classifier predictions. This is score replay, not fresh extraction.
- `header-scans/` and `header_stress.csv`: constructed scan copies with a visible text header and classification results/hashes. No extraction-quality claims are made for these copies.
- `ocr-disabled/` and `ocr_disabled.csv`: new same-version PyMuPDF4LLM outputs with OCR disabled. Enabled outputs remain in the historical archive; hardware and dependency environments differ.
- `summary.json`: means, paired bootstrap intervals, Wilson intervals, versions, runtime and process high-water RSS.

The reference-order control deliberately corrupts order. It establishes scorer sensitivity; it cannot measure how much of the original error was caused by incorrect ordering. Word multiset F1 has the opposite limitation: correct words in wrong fields still earn credit. Neither metric alone evaluates usable form extraction.

The classifier thresholds are fixed diagnostic choices, not tuned production settings. Counting text characters cannot establish whether the rest of a page needs OCR. A visible header is a controlled counterexample to that assumption.

## Completed results

The main diagnostic run took 2.62 seconds with process high-water RSS 388.70 MiB (excluding package installation). Pilot extraction calls took about 0.06 seconds each. This small cost reflects rescoring and OCR-disabled extraction, not running the four original engines again.

PyMuPDF4LLM minus Tesseract word-occurrence F1: +13.95 points, paired 95% CI [8.59, 19.67], exceeding the frozen 2-point lower-bound criterion. Original classifier labels: 90/90 correct; adding a text header changes scan detection from 30/30 to 0/30. Router replay remains below the best single engine. OCR-disabled extraction is empty on 30/30 scans.

`report.py` checks scan scores against the historical CSV and renders `scan-metrics.png` and `header-stress.png` using the saved summary. It requires matplotlib and the shared `table2png` renderer; numeric analysis does not depend on the rendering helper. `validation.json` records checks. Run rendering separately from scoring to preserve extraction artifacts.
