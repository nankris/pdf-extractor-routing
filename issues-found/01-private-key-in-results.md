# 01: an SSH private key was found in the local results/ folder (security)
- **Files:** `results/colab_key` (an OpenSSH private key), `results/colab_key.pub`, `results/ssh_help.txt`.
- **Probably** an ephemeral Colab VM key from the run, but that can't be verified, so I treated it as sensitive.
- **Action taken before publishing:** exclude the key files from git (`results/colab_key*` is in `.gitignore`). If the key was ever authorized on a persistent host, rotate it.
- Found during my review of the finished run on 21 Oct 2026.

## Status (21 Oct 2026, 22:25 IST): fixed for GitHub
- `results/colab_key` and `results/colab_key.pub` have **never been tracked** in this repo. I checked a fresh clone and `git log --all` (`.gitignore` excludes them). My push helper also refuses any file named `colab_key*`/`colab_rsa*`, and runs gitleaks plus a PEM-header regex before every push.
- `results/ssh_help.txt` *is* tracked. It is only the `colab ssh --help` usage text, with no key material, so it is harmless.
- A private archive of the working folder still contains the key. If that key was ever authorized on a persistent host, rotate it.
