# 01: an SSH private key is committed in results/ (SECURITY, must fix before any push)
- **Files:** `results/colab_key` (an OpenSSH PRIVATE KEY), `results/colab_key.pub`, `results/ssh_help.txt`.
- **Probably** an ephemeral Colab VM key from the run, but it can't be verified from here, so treat it as sensitive.
- **Action needed before the repo is pushed or shared:** exclude these three files (add `results/colab_key*` and `results/ssh_help.txt` to .gitignore, or move them out of the repo). If the key was ever authorized anywhere persistent, rotate it. Grok Bot did not delete them (standing rule: don't delete user data). This is flagged for the git worker.
- Found by the 21 Oct 2026 review (`/workspace/tig-review/_agent_logs/batches/131-pdf-extractor-routing.md`).

## Status (21 Oct 2026, 22:25 IST): fixed for GitHub
- `results/colab_key` and `results/colab_key.pub` have **never been tracked** in `nankris/pdf-extractor-routing`. I checked a fresh clone and `git log --all` (the repo's `.gitignore` excludes them). The push helper also refuses any file named `colab_key*`/`colab_rsa*`. It runs gitleaks plus a PEM-header regex before every push.
- `results/ssh_help.txt` *is* tracked. It is only the `colab ssh --help` usage text, with no key material, so it is harmless.
- The key is still in the Drive zip `repos/131-pdf-extractor-routing.zip`. If that key was ever authorized on a persistent host, rotate it.
