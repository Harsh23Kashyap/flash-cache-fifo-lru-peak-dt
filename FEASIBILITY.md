# Feasibility

Checked 2026-12-01 on this laptop (macOS arm64, Darwin 25.6.0), CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.11.15 (Homebrew python@3.11).
- Environment: environment/pyproject.toml and environment/uv.lock (33 packages). Pins taken from the authors' install/requirements.txt where it pins (numpy 1.24.2, pandas 1.5.3, scikit-learn 1.2.2, scipy 1.10.1); the unpinned names there are pinned here to early-2023 releases (jsonargparse 4.20.0, spookyhash 2.1.0, compress_pickle 2.1.0, commentjson 0.9.0, retry 0.9.2, psutil 5.9.4, tqdm 4.64.1, pqdict 1.2.0, redis 4.5.1) plus pytest 7.2.2. compress_json 1.0.8 could not resolve (it depends on support-developer, which is gone from PyPI), so the lock resolves compress_json from `>=1.1`.
- Not installed: lightgbm, matplotlib, seaborn, jupyterlab, ipywidgets. The RejectX and FIFO paths do not import them (the simulator wraps the lightgbm import in try and prints "Unable to import lightgbm").

## Install commands used

```
cd environment
UV_CACHE_DIR=<root>/cache/uv uv lock
UV_CACHE_DIR=<root>/cache/uv uv sync
```

## Pinned inputs

| Input | Location | Revision or hash |
|---|---|---|
| BCacheSim (Apache 2.0) | cache/repos/BCacheSim-ddeb2d8 (git clone, checked out) | ddeb2d8035483b5943fa57df1932ffc7d1134b6d |
| storage_0.1.tar.gz, 0.1% traces of 7 regions (Apache 2.0) | cache/datasets/baleen24/ | sha256 56750528f08f8830885639af69ff5538bf531faee046e82b43d315b96f0fdedf |
| results_release.csv.gz, authors' released run results | cache/datasets/baleen24/ | sha256 e2cdfe06ee2c77be500390308abb8be3782a8b229bb95363bac65bf2b9927d79 |
| Region1 trace inside the bundle | tectonic/201910/Region1/full_0_0.1.trace | md5 859229345a0fa792582df0db8cd56c4d (printed by the simulator) |

Trace sizes (bytes): Region1 7,117,125; Region2 2,382,568; Region3 2,864,525; Region4 12,080,643; Region5 16,187,893; Region6 18,210,254; Region7 19,951,760. Total unpacked bundle 79 MB.

## Preflight results

- Attempt 1 (results/baseline/rejectx-region1): exit 1 after 21 s, `ModuleNotFoundError: No module named 'redis'` (imported by episodic_analysis/local_cluster.py, not used for local runs). Fixed by pinning redis 4.5.1.
- Attempt 2 (results/baseline/rejectx-region1-attempt2): exit 1 after 4 s, `md5sum: command not found`; the simulator hashes the trace with a shell call to md5sum (cachesim/utils.py line 25). Fixed by adding /sbin to the run PATH.
- Attempt 3 (results/baseline/rejectx-region1-attempt3): exit 0, 77.8 seconds for the full 7-day Region1 trace (147,794 accesses), against 4 minutes on the authors' setup.
- Side effect outside the package: the simulator writes a memo pickle of the parsed trace to a hard-coded path, /tmp/cache-sim-accesses-<region>_<file>_<hash>_<kwargs>_batched.pkl (19 MB for Region1), and reads it back on later runs. It is generated locally from the pinned trace.

## Run budget

At 77.8 seconds for 7.1 MB of trace, and assuming time scales with trace size, the 6 evaluation traces (71.7 MB together) need about 13 CPU-minutes per arm, 26 for both arms; with 6 parallel workers that is about 5 to 8 minutes wall time, inside the 15-minute budget per run. This scaling is an estimate, not measured.
