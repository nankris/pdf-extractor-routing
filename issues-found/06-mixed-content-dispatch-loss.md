# Header-triggered dispatch failure loses the original form content

What: the earlier stress test measured wrong labels without measuring downstream content loss. A wrong label alone does not establish extraction damage.

Evidence: `mixed-content-controls/confirm-scores.csv` and saved text in `confirm/` show actual PyMuPDF embedded-text extraction on the 30 header-bearing scans. Original-content word-occurrence F1 averages 0.0871% (95% bootstrap CI 0–0.2300%); full-page F1 including the added header is 4.6062% [3.6546, 5.9044]. The reference-coverage control rules out omission of the header as the explanation.

Impact: a rule that interprets any substantial text layer as evidence against OCR can discard almost all raster form content. This is a constructed failure, not a prevalence estimate.

Fix/status: the frozen largest-image coverage check restores all 30 modified scan labels and keeps all 90 original labels. Outputs and three feature-timing passes are saved. This repair was motivated by a known counterexample; no independent corpus validation or repaired-route OCR accuracy was measured. Existing hard-table and repeated-engine-timing limitations remain.
