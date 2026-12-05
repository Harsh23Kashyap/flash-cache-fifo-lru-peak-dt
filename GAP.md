# Gap analysis: Baleen (Wong et al., USENIX FAST 2024)

## Demonstrated

- At a fixed flash write rate, Baleen lowers Peak Disk-head Time (DT) by 12% on average over the best baseline, RejectX, across 7 Meta Tectonic traces (Figure 1b), with per-trace reductions from 5% to 29% (Figure 9).
- Data and setting: simulator runs on 0.1% to 5% block-key samples of each trace with the cache scaled to a 400 GB equivalent; day 1 trains the models and later days are scored. Peak DT is the maximum backend load over 10-minute windows, from the counted DT model of Equation 1 (seek time plus bytes times transfer time).
- Assumptions: eviction is LRU for every policy (page 6); episodes assume a constant eviction age (page 6); the released code uses university testbed constants (11.5 ms seek, 143 MB/s), not Meta's, so absolute values differ from the paper (page 18).
- On Region1 nearly all of Baleen's gap over RejectX comes from prefetching: in Figure 9, admission alone is about 44.5% of no-cache peak load against about 45% for RejectX, and full Baleen is about 37%.

## Reproducible here

- The RejectX simulation on the Region1 0.1% sample (147,794 accesses over a 7-day trace) runs on this laptop's CPU through BCacheSim (Apache 2.0) with the public traces (Apache 2.0). The authors' released results table (17,910 runs) holds the row for the same configuration, so the baseline can be checked against a released output without retraining.
- Baleen itself is not reproduced here. Its ML policy needs lightgbm 3.3.5, which is not installed in this environment, and one Baleen simulation took about 30 minutes on the authors' setup, twice this package's 15-minute run budget.

## Weakness

- The policies minimize mean DT, while the target metric is peak DT; the paper names explicit peak optimization as future work (page 5), and admitting only during high load saved writes without lowering Peak DT (page 11).
- Eviction is held at LRU while admission and prefetching vary, so the paper does not show whether its Peak DT numbers depend on that choice. Production flash caches often use FIFO-style eviction to limit write amplification, and the paper reports unrealized early-eviction potential of 11% of mean DT (pages 11 to 12).
- Results come from block-sampled traces checked against a testbed at selected points (page 9); one sample per trace is released at 0.1%.

## Prior work

- The paper itself evaluates admission and prefetching policies under LRU only and lists segment-aware admission and early eviction as open (pages 11 to 12).
- Flashield (NSDI 2019) appears in the paper as an ML admission baseline; it changes admission, not eviction.
- No search of later work was done at quick depth, so whether a later paper compares FIFO and LRU eviction under RejectX on these traces is unknown.

## Outcomes

- Useful: under RejectX admission, FIFO and LRU eviction differ in peak load by at least 1 percentage point of the no-cache peak, in the same direction on all 6 evaluation traces. Either direction answers whether the LRU assumption matters for Peak DT.
- Tie: the difference is under 0.5 points on all 6 traces, meaning the eviction choice does not move Peak DT at this operating point.
- Failure: a run does not finish, the baseline check fails its tolerance, or the arms' flash write rates differ by more than 5% so that the comparison is confounded by write budget.
