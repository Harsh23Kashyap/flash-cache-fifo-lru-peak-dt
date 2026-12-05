# Protocol: FIFO against LRU eviction under RejectX admission

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 before any evaluation-cohort run. Sealed with `python3 -m prt seal` over this file, the runner and analysis scripts, the tests and the lockfiles (results/freeze.json).

## Question

In the Baleen simulator, with RejectX admission at the authors' Region1 example parameters, does replacing LRU eviction with FIFO eviction change Peak Disk-head Time (DT)?

## Hypothesis

FIFO eviction gives a higher Peak DT than LRU eviction. Mechanism: RejectX admits only segments seen before, LRU keeps segments that keep getting hit through a burst, and FIFO evicts them a fixed number of insertions after admission whether or not they are hit. Mechanism check: FIFO writes more to flash than LRU on at least 5 of 6 traces, because hot segments evicted early are re-admitted on their next miss.

Development slice (Region1, before the seal, excluded from the cohort): FIFO minus LRU peak load was +0.17 points of the no-cache peak (22.55% against 22.38%), mean DT saved fell from 27.47% to 25.72%, and FIFO wrote 37.31 MB/s against 35.62 MB/s (+4.7%). On Region1 the peak moved less than the mean, so a tie is a live outcome; the registered direction is unchanged.

## Data

Meta Tectonic 0.1% traces, sample 0, from storage_0.1.tar.gz (sha256 56750528f08f8830885639af69ff5538bf531faee046e82b43d315b96f0fdedf, Apache 2.0). Simulator BCacheSim at ddeb2d8035483b5943fa57df1932ffc7d1134b6d (Apache 2.0) with its public DT constants (11.5 ms per IO, 143 MB/s).

## Evaluation cohort

Rule fixed now: every trace in the bundle except the development slice. That is Region2, Region3 (trace group 201910), Region4 (202110), Region5, Region6, Region7 (20230325): 6 traces, full length, no `--limit` cut. Region1 was the development slice for the baseline check and the dev runs above and is not scored.

## Methods

Two arms per trace, otherwise identical configuration (scripts/simrun.py BASE_CONFIG): RejectX admission with threshold 1 and history probability 0.508154, 366.475 GB scaled cache, no RAM cache, no prefetching, 10-minute windows, statistics from 86,400 s on, PYTHONHASHSEED=0. Arm LRU uses the default eviction; arm FIFO sets `fifo: true`. The runner is scripts/run_extension.py; it refuses to start without an intact seal or if its output directory exists, runs the 12 simulations with 6 workers, keeps one gzip receipt per simulation and a progress.jsonl, and writes extension.json.

## Control

The LRU arm: the paper's own eviction policy, with the same admission policy, parameters, cache size and trace, so the two arms differ only in eviction order.

## Primary endpoint

Per trace, d = FIFO peak load minus LRU peak load, where peak load = 100 x (1 - PeakServiceTimeSavedRatio1), in percentage points of the no-cache peak. Numerical target: d of at least +1.0 point on all 6 traces.

## Analysis plan

- Independent unit: the trace (6 units). No clustering beyond trace; simulations are deterministic, so there are no seeds to vary (the Region1 LRU rerun matched the first run in every printed digit).
- Decision rule (scripts/analysis.py): supports if d is at least +1.0 on all 6; contradicts if d is at most -1.0 on all 6; tie if the absolute value of d is under 0.5 (the equivalence margin) on all 6; otherwise inconclusive. Also inconclusive if FIFO has the lower peak on a trace where the two arms' write rates differ by more than 5%.
- Discriminating power, one calculation: a two-sided sign test on 6 units reaches p = 2 x 0.5^6 = 0.031 only when all 6 agree; 5 units give 0.0625. So 6 is the smallest cohort that clears 0.05, the discordant-pair floor is 0 of 6, and the bundle has exactly 6 non-development traces. With rerun noise of 0.000 points, the minimum detectable effect is the 1.0-point decision threshold. The pipeline can show the paper's ordering: in the released table the RejectX against CoinFlip gap on Region1 is 13.2 points, 13 times that threshold.

## Secondary measures

Per trace and arm: mean DT saved (ServiceTimeSavedRatio1), flash write rate, IOPS saved ratio, wall seconds. Mechanism check count (FIFO write rate above LRU) out of 6. The ratio of the peak difference to the mean DT difference per trace, to test whether peak moves more than mean.

## Costs

12 simulations. Region1 took 72.7 to 77.8 seconds per run; scaling by trace size gives an estimated 26 CPU-minutes and 6 to 10 minutes wall time with 6 workers (estimate, not measured). Run through `python3 -m prt heavy`. Disk: run outputs of a few MB each plus one memo pickle per trace that the simulator writes to /tmp.

## Rerun tolerance

The clean rerun (`run_extension.py extension-rerun1`) must match every per-trace, per-arm peak load within 0.001 points and reproduce the same verdict. A larger difference is recorded as nondeterminism and both runs are reported.

## Failure handling

A failed simulation keeps its receipt and log; there are no retries inside a sealed run. If any of the 12 simulations fails, the verdict is inconclusive (incomplete) for that run. A correction goes into AMENDMENT-1.md and a new run directory, never into an existing one.

## Validation scope

A separate validator, written by a different agent without importing scripts/, recomputes each arm's peak load from the simulator's raw per-window stats in the cache_perf output (maximum over 10-minute windows after day 1, divided by the no-cache maximum) and checks the verdict. It does not cover the paper's Meta DT constants or any Baleen policy.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_extension.py extension-run1`
- The clean rerun: the same command with `extension-rerun1`.
- The validator (not written yet).
- Baleen and CoinFlip simulations; lightgbm is not installed.
