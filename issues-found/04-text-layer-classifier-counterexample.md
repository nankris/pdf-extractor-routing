# A text layer does not establish that a page needs no OCR

What: a frozen rule routes pages with fewer than 20 non-whitespace text characters to OCR, then uses vector drawing count to distinguish tables from digital text.

Evidence: `routing-diagnostics/classifier.csv` contains three classification passes and correct labels for all 90 original PDFs. `header_stress.csv` contains 30 copies of the scans with a visible text header; none is routed to the scan branch. The original raster content is retained.

Impact: clean page categories conceal a mixed-content failure. This deliberately constructed test does not estimate production prevalence, and no extraction-quality score was measured on the modified pages. Correct classification on the original corpus preserves the losing specialist mapping; it does not improve it.

Fix/status: documented with Wilson intervals and paired inputs. Future routing should test OCR need in image regions, not infer it solely from total text length. Any revised classifier requires independent validation.
