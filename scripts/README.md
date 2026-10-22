# Reproduction

All paths are relative to the experiment root. Use a Colab L4 for extraction. No hosted model API is used.

1. Install the packages pinned in `launch_remote.py`, plus reportlab, Pillow and requests for rebuilding inputs. Full resolved VM dependencies are in `results/environment.txt`.
2. `python scripts/build_data.py` builds 105 single-page PDFs from public Hugging Face data. It exits if `results/manifest.json` already exists. The manifest retains transformed ground truth and source IDs. Keep the saved manifest/PDFs for exact reproduction because PDF creation metadata can change hashes on regeneration.
3. On the VM, launch `nohup bash launch.sh > run.log 2>&1 &` as demonstrated in `launch_remote.py`. `run.py pilot` then `run.py confirm` skip existing per-page JSON records. Keep prior parsed text and record files together. Each engine uses a fresh process, with warm persistent models within that process. Failures remain results and are not retried automatically.
4. `python scripts/audit.py` checks all input hashes, unique dataset IDs, result completeness and parsed outputs.
5. `python scripts/analyze.py` regenerates raw CSV, summary JSON, bootstrap intervals and four PNGs, including the table image. Confirmation only determines verdicts.

`poll_remote.py` takes a checkpoint from only `/content/pdf-routing` and reports detached process status. A tar return code of 1 during an active job can mean a file changed while being archived; repeat after completion. Check `FINISHED confirm`, 420 result records and the audit before stopping the session.

`route.py` implements the preregistered mapping. It requires a caller-supplied type. It does not implement or evaluate automatic classification.

`source_text_metric.py` is copied unchanged from the source repository, with its MIT license in `SOURCE_LICENSE`. `remote.py` was an unsuccessful SSH transport fallback; the notebook CLI was used for actual transfers and job launches.

After analysis, `python scripts/report.py` builds writeup.md and a 900-1,300-word blog.md from summary.json and timing.json. Re-run after finalizing timing. The word-count and no-em-dash checks are built into that script.

For downstream work (for example my [RAG chunk-size test](https://github.com/nankris/rag-chunk-size-flip)), start with `results/parsed_index.csv`: each row identifies its input page, split, type, engine, text and structured-cell path, and whether it belongs to the preregistered route. The corpus manifest supplies independent truth and PDF paths. Empty `.txt` files are meaningful empty extraction outputs and must not be discarded silently.
