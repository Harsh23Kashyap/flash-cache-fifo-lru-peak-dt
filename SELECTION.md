# Paper selection: Nathan Beckmann, Carnegie Mellon University

Checked 2026-12-01. Speed rule for this package: at most 2 candidates, take the first that passes the feasibility gate (CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment about 15 minutes per run so that it and its clean rerun fit in 30 minutes, at a scale where the effect still shows).

## Candidate 1: Baleen: ML Admission & Prefetching for Flash Caches (USENIX FAST 2024)

- Authors and affiliations, from the USENIX cover page: Daniel Lin-Kit Wong (Carnegie Mellon University); Hao Wu (Meta); Carson Molder (UT Austin); Sathya Gunasekar, Jimmy Lu, Snehal Khandkar and Abhinav Sharma (Meta); Daniel S. Berger (Microsoft and University of Washington); Nathan Beckmann and Gregory R. Ganger (Carnegie Mellon University). Beckmann is author 9 of 10.
- Open access PDF: https://www.usenix.org/system/files/fast24-wong.pdf (26 pages: paper, references, artifact appendix, supplement). Presentation page: https://www.usenix.org/conference/fast24/presentation/wong
- Code: BCacheSim, https://github.com/wonglkd/BCacheSim, HEAD ddeb2d8035483b5943fa57df1932ffc7d1134b6d on 2026-12-01. LICENSE file read: Apache License, Version 2.0.
- Artifact repository: https://github.com/wonglkd/Baleen-FAST24, HEAD 4e3a9205b1f1bd72bffd66dd52bd5b06509089e9. No top-level LICENSE file (HTTP 404 for LICENSE on main). It holds a frozen BCacheSim copy as a submodule plus unlicensed notebooks and scripts; those stay in private/ and nothing from them is copied into public files.
- Data: Meta Tectonic bulk storage traces, https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/. The dataset page states: "These traces are licensed under the same terms as CacheLib (Apache 2.0)." The bundle storage_0.1.tar.gz holds the 0.1% traces, 1 sample each: 15 MB compressed, 76 MB uncompressed.

### Feasibility gate, candidate 1

| Check | Result | Evidence |
|---|---|---|
| Authorship | pass | Beckmann listed with Carnegie Mellon University on the USENIX cover page |
| Access | pass | open-access PDF downloaded, sha256 baed5b05c3505a65e30b82b8f9cf940436b66aa0c81a5978f7a16cb498496c68 |
| Artifact | pass | Python simulator under Apache 2.0; artifact README shows USENIX Available, Functional and Reproduced badges |
| Data | pass | public download, Apache 2.0, 0.1% bundle is 76 MB uncompressed |
| Compute fit | conditional pass | see below |
| Scale | conditional pass, risk noted | see below |

Compute fit. Install is `pip install -r install/requirements.txt` (lightgbm, numpy, pandas, scikit-learn, spookyhash, jsonargparse, compress_json, compress_pickle, retry, commentjson and small optional packages). CPU only, no GPU, no paid service. Whether spookyhash has a macOS arm64 wheel or builds from source through pip was not checked. The artifact README gives these times on the authors' setup for Region1 at the 0.1% sample: RejectX simulation 4 minutes, Baleen model training 25 seconds, Baleen simulation about 30 minutes. The full Baleen run is therefore over the 15-minute budget per run. The simulator has a `--limit` option ("Process at most this fraction of total IOPS"). If run time scales with requests processed, `--limit 0.4` would bring the Baleen run to about 12 minutes and RejectX to under 2 minutes. That estimate is unrun; the baseline stage must time it before the design is fixed.

Scale. The authors already shrink traces by sampling blocks with a proportionally smaller cache (the 0.1% sample with a 400 GB-equivalent cache). A trace prefix is a second, different cut. Figure 15 (testbed run on Region1) puts the peak on Day 5, so a prefix may drop the peak day and change Peak Disk-head Time. The design stage must check where the simulated peak falls before picking the cut. Stats start after the first trace day by default (`--stats-start` 86400 s), which matches the paper's split of day 1 for training and later days for testing.

Metric type. Disk-head Time is computed from counted IO misses and fetched bytes with fixed seek and transfer constants (Eq 1 of the paper), not measured wall-clock time. The released code uses the authors' testbed constants (11.5 ms seek, 143 MB/s per Figure 2), not Meta's, so absolute values are expected to differ from the paper.

### Substance scores, candidate 1

| Criterion | Score | Reason |
|---|---|---|
| Scientific value | 23/30 | Peer-reviewed FAST 2024 paper with a results-reproduced artifact badge; claims a 12% average Peak Disk-head Time reduction over the best baseline across 7 traces at a fixed flash write rate (Fig 1b), 5% to 29% per trace (Fig 9) |
| Centrality | 14/25 | Beckmann is a senior co-author, not first author; the topic sits under the CORGi project "Smart Caching Systems in the Datacenter" |
| Headroom | 15/20 | The paper reports a 16% remaining gap to its OPT policy (Fig 13) and names unrealized gains: segment-aware admission (11% of DT) and early eviction (11% of mean DT) |
| Scale invariance | 9/15 | Sampling with a scaled cache is the authors' own method; a time cut on top of it may move the peak |
| Application and fit | 9/10 | Trace-driven Python cache simulator with counted metrics; fits a computer architecture and caching focus |
| Total | 70/100 | |

## Candidate 2: LHD: Improving Cache Hit Rate by Maximizing Hit Density (USENIX NSDI 2018)

- Authors and affiliations, from the paper PDF on the official site: Nathan Beckmann (Carnegie Mellon University), Haoxian Chen (University of Pennsylvania), Asaf Cidon (Stanford University/Barracuda Networks). Beckmann is first author.
- Open access PDF: https://www.cs.cmu.edu/~beckmann/publications/papers/2018.nsdi.lhd.pdf
- Code: https://github.com/CMU-CORGI/LHD, HEAD 806ef466160c5e968efcc60d1e6476ab802f7f55. LICENSE file read: MIT-style permission notice, "Copyright (C) 2017-2018 by Carnegie Mellon University", with a request to cite the LHD paper.
- Data: no traces in the repository; trace sources and licenses not checked.
- Feasibility gate: not completed, because candidate 1 passed first. Known so far: the simulator is C++ with a Makefile (lhd.cpp, cache.cpp, repl.cpp), which means a compile-from-source step that the speed rule ranks below pip code.
- Substance scores: not scored, for the same reason.

## Chosen paper

Chosen paper: Baleen: ML Admission & Prefetching for Flash Caches (Wong et al., USENIX FAST 2024).

It is the first candidate to pass the gate: pip-installable Python simulator under Apache 2.0, public traces under Apache 2.0, and a counted metric rather than a timing study. The compute and scale passes are conditional on a reduced run whose time is unrun. The baseline stage must measure the RejectX and Baleen run times on this laptop and confirm the Region1 peak stays inside the chosen cut. If the reduced run cannot keep the Baleen versus RejectX gap visible within 15 minutes per run, the package should go back to candidate 2 or be parked.
