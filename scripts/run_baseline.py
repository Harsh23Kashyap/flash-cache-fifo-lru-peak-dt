"""Baseline check: the authors' RejectX example run on Region1 (0.1% sample 0), compared to their released row."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simrun  # noqa: E402

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "rejectx-region1"
    run_dir = os.path.join(simrun.PKG, "results", "baseline", name)
    receipt, summary = simrun.run_one(run_dir, "201910/Region1/full_0_0.1.trace")
    out = {"run": name, "returncode": receipt["returncode"], "seconds": receipt["seconds"],
           "timed_out": receipt["timed_out"], "summary": summary}
    with simrun.integrity.open_new(os.path.join(run_dir, "result.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
