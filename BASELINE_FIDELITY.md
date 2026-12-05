# Baseline fidelity

Reported, Ours and Tolerance were written at 22:35 on 2026-12-01, after the baseline run had been launched (22:35:01) and before any of its output was read. The run takes several minutes, so no result existed when these sections were fixed.

## Reported

Two reported values exist for the RejectX baseline on Region1.

1. Released output (primary check). The authors publish their intermediate results as results_release.csv.gz on the dataset site (https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/results_release.csv.gz, sha256 e2cdfe06ee2c77be500390308abb8be3782a8b229bb95363bac65bf2b9927d79, 17,910 rows by 820 columns). The row that matches the artifact's RejectX example configuration (Region1, trace group 201910, sample ratio 0.1%, sample start 0, cache 366.47461 GB, AP probability 0.508154, no prefetching, experiment 20230410_static_pf) reports:
   - write rate 35.624801 MB/s
   - PeakServiceTimeSavedRatio1 0.797696 (peak Disk-head Time 20.2% of the no-cache peak)
   - ServiceTimeSavedRatio1 0.282597 (mean Disk-head Time saved)
2. Paper figure (context only). Figure 9 (page 11) shows Region1 RejectX at about 45% of no-cache peak load, read off the image to about 1 point. The figure does not state its sample rate or sample count for Region1, so it is not the comparison target for a single 0.1% sample.

## Ours

- Simulator BCacheSim at ddeb2d8035483b5943fa57df1932ffc7d1134b6d (Apache 2.0), the same simulator the artifact freezes as a submodule; the released row came from the authors' 2023 runs, which may predate this commit.
- Python 3.11.15 on macOS arm64 with the pins in environment/uv.lock (numpy 1.24.2, pandas 1.5.3, scikit-learn 1.2.2 as in the authors' requirements file; compress_json resolved to a newer version because 1.0.8 depends on a package no longer on PyPI).
- Trace 201910/Region1/full_0_0.1.trace from storage_0.1.tar.gz (sha256 56750528f08f8830885639af69ff5538bf531faee046e82b43d315b96f0fdedf).
- Configuration: the example's parameter values (10-minute windows, statistics start after day 1, LRU eviction, 366.475 GB cache), set in scripts/simrun.py. PYTHONHASHSEED=0 and no credentials in the environment.
- Full trace length, no `--limit` cut, no retraining. No CoinFlip or Baleen run in this stage.

## Tolerance

Stated before reading any output:
- PeakServiceTimeSavedRatio1 within 0.005 of 0.797696 (absolute), so peak load between 19.7% and 20.7% of no cache.
- Write rate within 1% of 35.624801 MB/s.
- ServiceTimeSavedRatio1 within 0.005 of 0.282597.
- All three inside tolerance: verdict "within tolerance". Any one outside: record the gap and stop before designing on top of it, unless the difference is traced to a named code or configuration change.

## Verdict

Evidence label: released-output replay. Run results/baseline/rejectx-region1-attempt3 (exit 0, 77.8 seconds, receipt.json.gz kept). Attempts 1 and 2 failed before simulating and are kept with their receipts: attempt 1 lacked the redis module that the simulator imports, attempt 2 could not find md5sum on the restricted PATH.

| Quantity | Released row | Ours | Difference | Tolerance | Result |
|---|---|---|---|---|---|
| Flash write rate (MB/s) | 35.624801 | 35.624801 | 0 | 1% | within |
| IOPS saved ratio | 0.34583873374965635 | 0.34583873374965635 | 0 | not set | identical |
| PeakServiceTimeSavedRatio1 | 0.797696 | 0.776238 | -0.021458 | 0.005 | outside |
| ServiceTimeSavedRatio1 | 0.282597 | 0.274680 | -0.007917 | 0.005 | outside |
| No-cache DT total (ServiceTimeTotalOrig) | 3670.36 | 4171.65 | +13.7% | not set | differs |

Discrepancy decision. The counted outcomes match exactly: every admission and every hit is the same, since the write rate and the IOPS saved ratio agree to 16 significant digits. The two Disk-head Time ratios are outside tolerance, and the no-cache DT total is 13.7% higher with the same IO counts. That pattern points to the DT weights, not the cache: the public code computes DT from episodic_analysis/constants_public.py (11.5 ms per IO plus 128 kB segments at 143 MB/s, the university testbed constants), and the artifact README and paper page 18 state that Meta's constants, which produced the 2023 runs, are not released. The difference is traced to this named constant change, so the baseline is accepted for designing on top of it with one condition: every comparison in this package uses the public constants on both arms, and no absolute DT value from this package is compared with a paper number.

Ordering. The paper's ordering RejectX below CoinFlip in peak load is not rerun here. In the released table at a matched write rate (35.62 MB/s, no prefetching) it is 20.2% for RejectX against 33.4% for CoinFlip of the no-cache peak, a 13.2-point gap.
