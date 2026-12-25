# Image coverage does not establish OCR need

The combined-coverage safeguard fixed header and image-strip dispatch failures, but had no negative control with complete embedded text. Treating it as sufficient evidence for OCR need would overstate the result.

Frozen control: PLAN.md, 2026-10-26. All 30 original scans received invisible normalized human references. Every completed copy passed exact text equality and unchanged-render checks. Both coverage rules nevertheless selected OCR on 30/30; text-first selected it on 0/30. Embedded extraction alone scored 100% F1 by construction.

Evidence: searchable-layer-control/confirmation-unicode-raw.csv and confirmation-unicode-summary.json, with PDF/text artifacts alongside them. The article now presents coverage as an incomplete signal and explicitly distinguishes unnecessary dispatch from unmeasured OCR cost or damage. No production false-positive estimate or new policy validation is claimed.

Status: limitation demonstrated and disclosed; no replacement routing policy proposed.
