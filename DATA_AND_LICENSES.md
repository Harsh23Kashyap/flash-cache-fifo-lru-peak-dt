# Data and licenses

| Item | Where it lives | Version or hash | License | In the public release |
|---|---|---|---|---|
| Code written for this package (scripts/, validate/, tests/, website/ source, environment/ files) | this folder | see results/freeze.json for the sealed files | MIT (LICENSE) | yes |
| Run outputs (results/) | this folder, 4.8 MB for the first extension run | hashes in HANDOFF.md | MIT, as outputs of the MIT code run on Apache 2.0 data | yes |
| BCacheSim simulator | ../../cache/repos/BCacheSim-ddeb2d8, not copied here | commit ddeb2d8035483b5943fa57df1932ffc7d1134b6d | Apache 2.0 (LICENSE file read) | no; fetched by codex-tasks.json "simulator clone" |
| Meta Tectonic traces, 0.1% bundle (storage_0.1.tar.gz) | ../../cache/datasets/baleen24/ | sha256 56750528f08f8830885639af69ff5538bf531faee046e82b43d315b96f0fdedf | Apache 2.0, as stated on https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/ | no; fetched by codex-tasks.json "download traces" |
| Authors' released run results (results_release.csv.gz) | ../../cache/datasets/baleen24/ | sha256 e2cdfe06ee2c77be500390308abb8be3782a8b229bb95363bac65bf2b9927d79 | Apache 2.0, same dataset page | no; same step |
| Baleen paper PDF | private/paper/, from https://www.usenix.org/system/files/fast24-wong.pdf | sha256 baed5b05c3505a65e30b82b8f9cf940436b66aa0c81a5978f7a16cb498496c68 | open access, copyright with the authors | no; cited by URL |
| Baleen-FAST24 artifact repository files (README, example config, notebook, scripts) | private/code/ and private/artifact/ | commit 4e3a9205b1f1bd72bffd66dd52bd5b06509089e9 | no LICENSE file found | no; nothing copied into public files |
| Python packages | environment/.venv, from environment/uv.lock | 33 locked packages, pinned in environment/pyproject.toml | each package's own license; installed metadata gives BSD-3-Clause for numpy and pandas, new BSD for scikit-learn, MIT for pytest, spookyhash and redis | no; installed by `uv sync --frozen` |
| Site build tools | website/node_modules, from website/package-lock.json | Vite 7.3.8, TypeScript 5.9.3 | MIT; Apache 2.0 | no; installed by `npm ci` |

The simulator writes parsed-trace pickles to /tmp at run time (hard-coded in its cachesim/utils.py). They are derived from the Apache 2.0 traces and are not part of this package.
