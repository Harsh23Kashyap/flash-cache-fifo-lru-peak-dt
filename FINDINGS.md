# Findings

Paper: Baleen: ML Admission & Prefetching for Flash Caches (Wong et al., USENIX FAST 2024, https://www.usenix.org/system/files/fast24-wong.pdf). The paper holds eviction at LRU for every policy it compares (page 6). This package tested that one choice: with RejectX admission at the authors' Region1 example parameters, does FIFO eviction change peak Disk-head Time (DT) compared with LRU?

## Primary result

Inconclusive under the registered rule. PROTOCOL.md, sealed before any evaluation run, set the target as d of at least +1.0 point on all 6 evaluation traces, where d is FIFO peak load minus LRU peak load in percentage points of the no-cache peak. 3 of 6 traces reached it. The signs were 4 positive, 1 zero and 1 negative, so the two-sided sign test does not reach its unanimous floor of p = 0.031 at n = 6.

| Trace | LRU peak load (control) | FIFO peak load | d (points) | FIFO write rate against LRU |
|---|---|---|---|---|
| Region2 | 17.186% | 17.186% | 0.000 | +3.0% |
| Region3 | 35.624% | 36.261% | +0.637 | +2.1% |
| Region4 | 17.050% | 16.971% | -0.079 | +6.6% |
| Region5 | 30.665% | 33.101% | +2.436 | +6.0% |
| Region6 | 66.868% | 72.269% | +5.401 | +11.0% |
| Region7 | 65.762% | 67.441% | +1.679 | +7.4% |

Peak load is the highest backend DT over 10-minute windows after day 1, as a percentage of the same peak with no cache. Lower is better. The LRU arm is the control: it is the paper's own eviction policy, run with the same admission policy, parameters, cache size and trace, so the two arms differ only in eviction order.

The protocol fixed the precision floor at the 1.0-point decision threshold, because rerun noise was 0.000 points. Region2, Region3 and Region4 fall below that floor, so on those 3 traces this setup cannot tell FIFO from LRU. On the other 3 (Region5, Region6, Region7) FIFO raised peak load by 1.679 to 5.401 points.

Region4 also trips the registered confound clause. FIFO had the lower peak there, by 0.079 points, while writing 6.6% more to flash than LRU. That is above the 5% bound, so the lower peak could come from the extra writes rather than from eviction order.

Evidence: actual local execution (results/extension-run1/extension.json, 12 of 12 simulations exited 0); separately implemented local validation (results/extension-run1-validation.json, 107 of 107 checks passed and 8 of 8 planted corruptions rejected; the validator recomputes peak load from the simulator's per-window counters and imports nothing from the runner code); clean rerun (results/rerun.json, 60 of 60 raw result values bit-identical, largest peak-load difference 0.0 points against a 0.001 tolerance, same verdict).

## Secondary measures

- Mechanism check passed. FIFO wrote more to flash than LRU on 6 of 6 traces, by 2.1% to 11.0%, which fits hot segments being evicted early and admitted again on their next miss. The registered bar was 5 of 6.
- Mean DT saved was lower under FIFO on 6 of 6 traces, by 0.49 to 3.61 points.
- The hypothesis expected the peak to move more than the mean. The ratio of the peak difference to the mean DT drop was 0.00, 0.79, -0.16, 0.84, 1.50 and 0.69 for Region2 to Region7, so the peak moved more than the mean on 1 of 6 traces (Region6).
- Development slice (Region1, run before the seal and not scored): d was +0.17 points and FIFO wrote 4.7% more.

## Baseline check

Before the extension, a RejectX run on Region1 was compared with the authors' released results row for the same configuration (released-output replay). The flash write rate (35.624801 MB/s) and the IOPS saved ratio matched exactly. The two DT ratios fell outside the tolerance set before the run: peak DT saved ratio 0.776 against 0.798 released, mean DT saved ratio 0.275 against 0.283. The no-cache DT total was 13.7% higher with identical IO counts, which points at the DT weights rather than the cache. The public simulator uses university testbed constants (11.5 ms per IO, 143 MB/s), and the paper states on page 18 that the Meta constants behind the released runs are not public. Both arms here use the public constants, and no absolute DT value from this package is compared with a paper number.

## What failed

- The registered target: 3 of 6 traces reached it, not 6 of 6.
- The Region4 confound clause, described above.
- The baseline DT ratios, outside tolerance and traced to the unreleased constants.
- Two early baseline attempts exited before simulating, one for a missing redis module and one because md5sum was not on PATH. Both are kept with their receipts.
- The cost estimate. The 12 simulations took 2,033 s summed, above the 26 CPU-minute estimate in PROTOCOL.md. Wall time was 6 min 35 s with 6 workers.

## Limits

- One 0.1% sample (sample 0) per trace, from the public bundle. A different sample could move the 3 traces near the floor.
- One operating point: 366.475 GB scaled cache, RejectX with history probability 0.508154, no RAM cache, no prefetching. Other cache sizes and write budgets were not run.
- The arms are not matched on write rate. The paper compares policies at a fixed flash write rate, while here FIFO wrote 2.1% to 11.0% more than LRU, so each d mixes eviction order with write budget.
- Public DT constants, not Meta's, on both arms.
- The simulator is deterministic. The clean rerun shows the pipeline repeats exactly; it says nothing about variation across samples.
- Novelty was not searched at quick depth, so a later paper may already compare FIFO and LRU under RejectX on these traces.

## Unrun

- Baleen and CoinFlip under FIFO eviction. lightgbm is not installed, and one Baleen simulation took about 30 minutes on the authors' setup. No command was written for it in this package.
- A write-matched comparison that tunes the FIFO arm's admission probability per trace until its write rate equals the LRU arm's. No command was written.
- Other samples, sample ratios and cache sizes.
- A check of the paper's absolute DT numbers, which needs Meta's DT constants; they are not released.
