# validate

validate_extension.py: a separate validator for the extension. It reads only the raw run outputs and imports nothing from scripts/. It recomputes peak load from the per-window counters in the simulator's cache_perf stats files and checks membership, arm flags, receipt input hashes against the trace files, the verdict, and 8 planted corruptions.

- `python3 -B validate/validate_extension.py check <run-name>` writes results/<run-name>-validation.json.
- `python3 -B validate/validate_extension.py rerun <first-run> <rerun>` compares two runs.

It refuses to overwrite an existing record, and the trace-hash checks need the traces under ../../cache. To re-check the saved run without touching the first record, run it on a copy (this is the codex-tasks.json step "validator recheck"); expected output: `extension-run1: 107 of 107 checks ok; 8 of 8 corruptions rejected; verdict inconclusive; passed True`.
