# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. claims.json holds the same entries with display_values.

## C1

Under the registered rule the result is inconclusive: FIFO minus LRU peak load reached the +1.0-point target on 3 of 6 evaluation traces.

- Label: clean rerun
- Evidence: results/extension-run1/extension.json#/analysis/verdict, results/extension-run1-validation.json#/recomputed/counts/traces_at_target, results/rerun.json#/verdict

## C2

d was 0.000 points on Region2, +0.637 on Region3, -0.079 on Region4, +2.436 on Region5, +5.401 on Region6 and +1.679 on Region7, in percentage points of the no-cache peak.

- Label: clean rerun
- Evidence: results/extension-run1/extension.json#/analysis/per_trace, results/extension-run1-validation.json#/recomputed/primary_endpoint, results/rerun.json#/max_abs_peak_difference_points

## C3

LRU (control) against FIFO peak load, percent of the no-cache peak: Region2 17.186% and 17.186%, Region3 35.624% and 36.261%, Region4 17.050% and 16.971%, Region5 30.665% and 33.101%, Region6 66.868% and 72.269%, Region7 65.762% and 67.441%.

- Label: clean rerun
- Evidence: results/extension-run1-validation.json#/recomputed/peak_load_points, results/extension-run1/extension.json#/runs

## C4

The signs were 4 positive, 1 zero and 1 negative, so the two-sided sign test does not reach its unanimous floor of p = 0.031 at n = 6.

- Label: clean rerun
- Evidence: results/extension-run1-validation.json#/recomputed/counts, results/extension-run1/extension.json#/analysis/sign_test_two_sided_p_if_unanimous

## C5

On 3 of 6 traces (Region2, Region3, Region4) d is below the 1.0-point precision floor, so this setup cannot tell FIFO from LRU there; on the other 3, FIFO raised peak load by 1.679 to 5.401 points.

- Label: clean rerun
- Evidence: results/extension-run1/extension.json#/analysis/per_trace, PROTOCOL.md

## C6

Region4 trips the confound clause: FIFO had the lower peak by 0.079 points while writing 6.6% more to flash than LRU, above the 5% bound.

- Label: clean rerun
- Evidence: results/extension-run1-validation.json#/recomputed/counts/confound_traces, results/extension-run1/extension.json#/analysis/per_trace/Region4

## C7

FIFO wrote more to flash than LRU on 6 of 6 traces, by 2.1% to 11.0%; the per-trace gaps were +3.0%, +2.1%, +6.6%, +6.0%, +11.0% and +7.4% for Region2 to Region7.

- Label: clean rerun
- Evidence: results/extension-run1-validation.json#/recomputed/write_rate_rel_gap, results/extension-run1/extension.json#/analysis/mechanism_fifo_writes_more

## C8

Mean DT saved was lower under FIFO on 6 of 6 traces, by 0.49 to 3.61 points.

- Label: clean rerun
- Evidence: results/extension-run1-validation.json#/recomputed/counts/fifo_mean_dt_saved_lower, results/extension-run1/extension.json#/runs

## C9

The ratio of the peak difference to the mean DT drop was 0.00, 0.79, -0.16, 0.84, 1.50 and 0.69 for Region2 to Region7, so the peak moved more than the mean on 1 of 6 traces (Region6).

- Label: clean rerun
- Evidence: results/extension-run1/extension.json#/runs, results/extension-run1/extension.json#/analysis/per_trace

## C10

A separately written validator passed 107 of 107 checks and rejected 8 of 8 planted corruptions, recomputing peak load from the simulator's per-window counters.

- Label: separately implemented local validation
- Evidence: results/extension-run1-validation.json#/passed, results/extension-run1-validation.json#/corruption_tests, results/extension-rerun1-validation.json#/passed

## C11

The clean rerun matched: 60 of 60 raw result values bit-identical, largest peak-load difference 0.0 points against a 0.001 tolerance, same verdict.

- Label: clean rerun
- Evidence: results/rerun.json#/raw_results_bit_identical, results/rerun.json#/max_abs_peak_difference_points, results/rerun.json#/matched

## C12

The 12 simulations took 2,033 s summed against a 26 CPU-minute estimate, and 6 min 35 s of wall time with 6 workers.

- Label: actual local execution
- Evidence: results/extension-run1/extension.json#/runs, results/extension-run.json#/started, results/extension-run.json#/finished

## C13

Development slice (Region1, run before the seal and not scored): d was +0.17 points and FIFO wrote 4.7% more.

- Label: actual local execution
- Evidence: results/devslice/devslice.json, PROTOCOL.md

## C14

Against the authors' released Region1 RejectX row, the flash write rate (35.624801 MB/s) and IOPS saved ratio matched exactly; peak DT saved ratio was 0.776 against 0.798 and mean DT saved ratio 0.275 against 0.283, outside tolerance.

- Label: released-output replay
- Evidence: BASELINE_FIDELITY.md, results/baseline/rejectx-region1-attempt3

## C15

The no-cache DT total was 13.7% higher with identical IO counts, which points at the DT weights: the public simulator uses testbed constants (11.5 ms per IO, 143 MB/s), and the paper states on page 18 that Meta's constants are not public.

- Label: released-output replay
- Evidence: BASELINE_FIDELITY.md, SOURCES.md

## C16

The paper holds eviction at LRU for every policy it compares (page 6) and reports that Baleen lowers peak DT by 12% on average over RejectX across 7 traces; neither was run here.

- Label: unrun
- Evidence: GAP.md, SOURCES.md

## C17

Baleen and CoinFlip under FIFO eviction, a write-matched FIFO arm, other samples and cache sizes, and the paper's absolute DT numbers were not run.

- Label: unrun
- Evidence: PROTOCOL.md, FEASIBILITY.md
