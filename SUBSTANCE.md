# Substance

## What an expert learns

In the Baleen simulator with RejectX admission at the Region1 example parameters, swapping LRU for FIFO eviction raised peak load by 1.679 to 5.401 points of the no-cache peak on 3 of 6 Meta traces and moved it by under 1.0 point on the other 3, so the paper's LRU assumption matters for peak DT on some traces and not others at this operating point.

## Strongest objection

The two arms were not matched on flash write rate. FIFO wrote 2.1% to 11.0% more than LRU, and the paper compares policies at a fixed write rate, so each per-trace difference mixes eviction order with write budget. A write-matched FIFO arm (admission probability tuned per trace) was not run. On top of that, each trace is a single 0.1% sample, the public DT constants differ from Meta's, and the 3 traces near the 1.0-point floor could change sign under another sample.

## Auditor verdict

Accept, not thin. The question tests one assumption the paper holds fixed (LRU eviction), the control is the paper's own setting, the rule was sealed before the runs, and the result is reproduced bit for bit and recomputed by a separate validator (107 of 107 checks). What it does not show is a write-matched comparison, so the 1.679 to 5.401 point rises are a joint effect of eviction order and the extra writes it causes, as the strongest objection says. Checked by the auditor on 2026-12-02; details in AUDIT.md.
