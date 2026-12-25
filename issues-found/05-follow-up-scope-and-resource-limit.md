# Hard-table generalization remains untested

What: the proposed broader comparison needs spanning-cell labels and fresh extraction with a table model. The archived corpus has regular grids and position-blind cell F1.

Evidence: `results/summary.json` reports Docling maximum sampled host RSS of 3160.49 MiB, above the follow-up's roughly 3 GB limit. This observation does not prove every CPU configuration would exceed the limit. No hard-table extraction was attempted or claimed.

Impact: diagnostics on the archived corpus cannot establish gains on complex tables or generalize to new document families. Classifier timing repeats do not replace repeated extraction timing.

Fix/status: retain the narrower frozen mechanism study in `PLAN.md`. All three diagnostic checks completed on CPU; no GPU result is pending. Hard-table claims remain unsupported. The early preparation also recorded a missing pip module in `routing-diagnostics/install.log`; package installation subsequently succeeded, with resolved versions saved in `summary.json`.
