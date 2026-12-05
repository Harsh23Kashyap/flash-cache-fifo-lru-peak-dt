# Ideas

## Candidates

1. FIFO instead of LRU eviction under RejectX admission, same RejectX parameters, scored on Peak DT. Cost: 2 simulations per trace, no ML training. Chosen.
2. Peak-window length: RejectX Peak DT saving with 3600-second windows (the simulator's default) against the paper's 10-minute windows. Cost: 1 extra simulation per trace. Not chosen: it checks the metric definition rather than a policy, and the paper fixes 10 minutes.
3. Write-budget convergence (Figure 10 claim that admission-only policies converge as write rate grows): RejectX against CoinFlip at twice the write rate. Not chosen: the authors' released results table already holds this grid for Region1, so it would repeat a released answer.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Flashield (Eisenman et al., NSDI 2019), cited by Baleen as an ML admission baseline; it changes which objects enter flash, not how they leave. Within the Baleen paper, early eviction is named as unrealized potential (pages 11 to 12) but no eviction policy other than LRU is evaluated.

## Chosen hypothesis

Under RejectX admission with the authors' Region1 example parameters (366.475 GB scaled cache, history probability 0.508154, no prefetching), FIFO eviction gives a higher Peak DT than LRU eviction.

Mechanism: RejectX admits a segment only on a repeat sighting, so admitted segments have already shown reuse. LRU moves a segment to the head on each hit, so segments hit repeatedly during a burst stay cached through it; FIFO evicts them a fixed number of insertions after admission, hit or not. Peak windows on these traces are burst windows where the cache does most of its work (the released Region1 row saves 80% of peak DT against 28% of mean DT), so losing in-burst hits should show up in the peak more than in the mean.

Development slice, run before the seal and excluded from scoring: on Region1, FIFO minus LRU peak load was +0.17 points and mean DT saved fell by 1.75 points, so there the peak moved less than the mean. The direction stays registered as above; PROTOCOL.md records these numbers and keeps the tie as a possible outcome.

Mechanism check: the FIFO arm writes more to flash than the LRU arm on at least 5 of 6 traces, because hot segments evicted early get re-admitted on the next miss.

Outcomes that can be told apart:
- supports: FIFO peak load minus LRU peak load is at least +1.0 percentage point of the no-cache peak on all 6 evaluation traces;
- contradicts: the difference is at most -1.0 point on all 6;
- tie: the absolute difference is under 0.5 points on all 6;
- inconclusive: any other pattern, or write rates differing by more than 5% between arms on a trace where FIFO has the lower peak load.
