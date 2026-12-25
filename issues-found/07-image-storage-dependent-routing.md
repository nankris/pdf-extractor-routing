# Largest-image routing depends on PDF image storage

What: the header safeguard checks the largest raster bounding box. Splitting a scan into smaller image objects defeats it without changing visible content.

Evidence: `image-storage-ablation/confirmation-raw.csv` and `confirmation-summary.json`. With the same text header, the largest-image rule selects OCR on 30/30 single-image forms and 0/30 four-strip forms. Paired render hashes match for every form. Embedded-text F1 is 0.0871% [0, 0.2300%] on either representation.

Impact: success on a constructed header suite does not establish robustness even to PDF storage changes. A page can look identical and follow a different route.

Fix/status: a frozen union-of-image-rectangles rule restores 30/30 strip decisions and preserves 90/90 original labels. It avoids overlap double-counting but is not validated for production OCR need. No repaired-route OCR quality is claimed.

Construction failure: the first confirmation attempt stopped before scoring at its rendering-integrity assertion because fractional page coordinates affected strip-edge rasterization. Its two PDFs remain in `image-storage-ablation/confirm/`. Aligning page coordinates to raster pixels fixed construction; a corrected excluded pilot preceded confirmation. PLAN.md records the correction. Earlier results remain untouched.
