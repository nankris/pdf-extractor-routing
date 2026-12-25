# Issues found
| # | Issue | Severity | Status |
|---|---|---|---|
| 01 | [SSH private key in results/](01-private-key-in-results.md) | **Security** | Fixed for GitHub (never tracked; push guard added) |
| 02 | [Headline driven by 30 scans; PyMuPDF4LLM OCRs silently](02-result-driven-by-30-scan-pages.md) | Medium (interpretation) | Disclosed in the write-up |
| 03 | [Scan metric and OCR controls](03-scan-metric-and-ocr-controls.md) | Interpretation | Rescored; scope disclosed |
| 04 | [Text-layer classifier counterexample](04-text-layer-classifier-counterexample.md) | Robustness | Controlled failure demonstrated |
| 05 | [Hard-table scope and resource limit](05-follow-up-scope-and-resource-limit.md) | Generalization | Remains untested |
| 06 | [Mixed-content dispatch loss](06-mixed-content-dispatch-loss.md) | Content loss | Measured; dispatch safeguard passes constructed suite |
| 07 | [Image-storage-dependent dispatch](07-image-storage-dependent-routing.md) | Robustness | Pixel-identical counterexample; union safeguard passes scoped control |
| 08 | [Coverage does not establish OCR need](08-coverage-does-not-establish-ocr-need.md) | Interpretation / specificity | Negative control fails both coverage rules; disclosed |
| 09 | [Hidden-text font substitution](09-hidden-text-font-substitution.md) | Control construction | Integrity gate caught substitution; embedded font fixes all pages |
