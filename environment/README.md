# Environment setup on a fresh machine

Needs uv, Python 3.11, git, curl and an `md5sum` binary on PATH (macOS has /sbin/md5sum). CPU only; about 100 MB of downloads.

1. Simulator, pinned commit (Apache 2.0):
   ```
   git clone https://github.com/wonglkd/BCacheSim <root>/cache/repos/BCacheSim-ddeb2d8
   git -C <root>/cache/repos/BCacheSim-ddeb2d8 checkout ddeb2d8035483b5943fa57df1932ffc7d1134b6d
   ```
2. Traces and the authors' released results (Apache 2.0), then check the hashes in FEASIBILITY.md:
   ```
   cd <root>/cache/datasets/baleen24
   curl -fLO https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/storage_0.1.tar.gz
   curl -fLO https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/results_release.csv.gz
   shasum -a 256 storage_0.1.tar.gz results_release.csv.gz
   tar xzf storage_0.1.tar.gz && mv storage tectonic
   ```
3. Python environment from the lockfile:
   ```
   cd environment && uv sync --frozen
   ```
4. Check: `environment/.venv/bin/python -m pytest tests -q` from the package root.

`<root>` is the professor-research folder that holds toolkit/, cache/ and projects/. The run scripts in scripts/ locate the simulator, traces and interpreter from these paths, and run the simulator with a minimal environment (PATH=/usr/bin:/bin:/sbin, PYTHONHASHSEED=0, no credentials).
