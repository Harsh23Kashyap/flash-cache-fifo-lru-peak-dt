# scripts

Runners and the decision rule. analysis.py, simrun.py and run_extension.py are sealed with PROTOCOL.md (results/freeze.json); check with `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .` from the package folder.

- simrun.py: builds one BCacheSim run directory and runs the simulator with a minimal environment, writing a receipt with the exit code and the input file hashes.
- analysis.py: per-trace d (FIFO minus LRU peak load, in points of the no-cache peak), the target, the confound clause and the sign-test floor.
- run_baseline.py: the Region1 RejectX run compared with the authors' released row. `python3 -B scripts/run_baseline.py <name>`
- run_devslice.py: the Region1 development slice (LRU rerun and FIFO), run before the seal.
- run_extension.py: the sealed extension, 6 traces by 2 arms. `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- python3 -B scripts/run_extension.py <new-run-name>`

The simulator and traces are found under ../../cache (see environment/README.md). Each runner writes to a new folder under results/.
