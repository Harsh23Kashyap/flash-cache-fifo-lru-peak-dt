# tests

test_runners.py: 6 unit tests. Four cover the decision rule in scripts/analysis.py (support, contradict and inconclusive cases, the write-gap confound, the sign-test floor); two check that the runner refuses to start without a valid seal or over an existing output. Sealed with PROTOCOL.md.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`
