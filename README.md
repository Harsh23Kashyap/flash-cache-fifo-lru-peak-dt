# FIFO against LRU eviction under RejectX admission on the Baleen traces

An independent study of the paper Baleen: ML Admission & Prefetching for Flash Caches (Wong et al., USENIX FAST 2024, https://www.usenix.org/system/files/fast24-wong.pdf). The paper holds eviction at LRU for every policy it compares (page 6). This package tests that one choice in the authors' public simulator.

## Question

With RejectX admission at the authors' Region1 example parameters, does FIFO eviction change peak disk-head time (DT) compared with LRU?

## Finding

Inconclusive under the rule registered before any evaluation run. The target was d, FIFO peak load minus LRU peak load, of at least +1.0 point of the no-cache peak on all 6 evaluation traces. 3 of 6 traces reached it.

| Trace | LRU peak load (control) | FIFO peak load | d (points) |
|---|---|---|---|
| Region2 | 17.186% | 17.186% | 0.000 |
| Region3 | 35.624% | 36.261% | +0.637 |
| Region4 | 17.050% | 16.971% | -0.079 |
| Region5 | 30.665% | 33.101% | +2.436 |
| Region6 | 66.868% | 72.269% | +5.401 |
| Region7 | 65.762% | 67.441% | +1.679 |

Peak load is the highest backend DT over 10-minute windows after day 1, as a percentage of the same peak with no cache; lower is better. The LRU arm is the control: same admission policy, parameters, cache size and trace, so the arms differ only in eviction order. The signs were 4 positive, 1 zero and 1 negative, so the two-sided sign test does not reach its unanimous floor of p = 0.031 at n = 6. Region4 trips the registered confound clause: FIFO had the lower peak there while writing 6.6% more to flash than LRU, above the 5% bound.

Main limit: the arms are not matched on write rate. FIFO wrote 2.1% to 11.0% more than LRU on 6 of 6 traces, while the paper compares policies at a fixed write rate.

## What was reproduced, extended and built

- Reproduced (released-output replay): a RejectX run on Region1 against the authors' released results row. The flash write rate (35.624801 MB/s) and IOPS saved ratio matched exactly. The two DT ratios fell outside tolerance (peak DT saved ratio 0.776 against 0.798), traced to DT constants: the public simulator uses testbed constants, and the paper states on page 18 that the Meta constants are not public.
- Extended and measured: FIFO against LRU under RejectX on 6 traces (Region2 to Region7), 12 simulations. A separately written validator recomputed peak load from the simulator's per-window counters and passed 107 of 107 checks, rejecting 8 of 8 planted corruptions. A clean rerun matched on 60 of 60 raw result values.
- Built: a static site in website/ that shows the paper's setup beside this result, a tray per trace with its evidence, a compare view and an exportable trace card that website/tools/check_export.py checks.

## Run it

All paths are relative to this folder. The toolkit sits at ../../toolkit and shared downloads at ../../cache.

1. Environment and data: follow environment/README.md (simulator at commit ddeb2d8, the 0.1% trace bundle and the released results, Python 3.11 from environment/uv.lock).
2. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (6 tests).
3. Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
4. Validator on the saved outputs: see validate/README.md. It refuses to overwrite an existing record, so run it on a copy.
5. Rerun: `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- python3 -B scripts/run_extension.py <new-run-name>` (12 simulations; the first run took 6 min 35 s of wall time with 6 workers here).
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). Set `SITE_BASE` at build time to serve under a sub-path.

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label: clean rerun (10 claims), separately implemented local validation (1), actual local execution (2), released-output replay (2) and unrun (2). Paper-reported numbers are labelled unrun because this package did not run them.

## Limits

- One 0.1% sample per trace; another sample could move the 3 traces below the 1.0-point floor.
- One operating point: 366.475 GB scaled cache, no RAM cache, no prefetching.
- Write rates not matched between the arms.
- Public DT constants on both arms, so no absolute DT value here is compared with a paper number.
- The simulator is deterministic; the rerun shows the pipeline repeats, not how results vary across samples.
- Novelty was not searched.
- Not run: Baleen and CoinFlip under FIFO, a write-matched FIFO arm, other samples and cache sizes.

## Licenses and credits

- Code in this package: MIT (LICENSE).
- BCacheSim (simulator, run from a pinned clone, not copied here): Apache 2.0. Meta Tectonic traces and the released results: Apache 2.0, as stated on the dataset page. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.
- The paper PDF is not redistributed.

Built by Harsh Kashyap. An independent study of Baleen: ML Admission & Prefetching for Flash Caches; not affiliated with or endorsed by its authors.
