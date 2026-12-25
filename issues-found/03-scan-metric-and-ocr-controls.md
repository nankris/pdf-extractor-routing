# Scan ranking mixes content recovery and reference order

What: normalized edit similarity penalizes disagreement with FUNSD annotation order. The original scan gap cannot be described as pure recognition quality.

Evidence: `routing-diagnostics/scan_metrics.csv` and `summary.json`. On the same 30 scans, order-free word-occurrence F1 is 75.68% for PyMuPDF4LLM versus 61.73% for Tesseract; paired difference 13.95 points, 95% CI [8.59, 19.67]. Reversing reference order reduces PyMuPDF4LLM edit similarity from 60.58% to 21.84%, while multiset F1 is invariant.

Impact: the ranking survives ignoring order, but neither metric measures correct form-field assignment. The reversal is a sensitivity control, not an error decomposition.

Fix/status: retain both metrics and delimit the claim. Same-version PyMuPDF4LLM with `use_ocr=False` returns empty normalized text on all 30 scans (`ocr_disabled.csv` and `ocr-disabled/`). OCR-enabled outputs remain historical; environments differ, so this is not a clean timing or OCR-backend comparison.
