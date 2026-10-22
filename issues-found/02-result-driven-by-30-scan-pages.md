# 02: the headline −3.38 pp comes entirely from 30 scanned pages, and the "text reader" secretly OCRs
- Digital pages (100%) and synthetic tables (99.91%) are at ceiling for every structured engine. The composite gap is exactly (50.44 − 60.58)/3: Tesseract vs PyMuPDF4LLM on 30 FUNSD scans.
- PyMuPDF4LLM 1.28.2 silently runs RapidOCR on image pages (see deviations.md). So the "universal" winner is itself an OCR hybrid, and H1's premise (text readers fail on scans) was broken by a library default.
- The scan NES metric also scores FUNSD's annotation reading order.
- Status: disclosed in the write-up. Possible stronger follow-up (CPU-feasible): more scanned pages (e.g. 200 FUNSD+SROIE pages), PyMuPDF4LLM with OCR disabled vs enabled as an explicit ablation, and harder tables (PubTabNet).
