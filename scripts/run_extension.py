"""Sealed extension: RejectX with LRU and with FIFO eviction on the 6 evaluation traces."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import simrun  # noqa: E402

COHORT = {
    "Region2": "201910/Region2/full_0_0.1.trace",
    "Region3": "201910/Region3/full_0_0.1.trace",
    "Region4": "202110/Region4/full_0_0.1.trace",
    "Region5": "20230325/Region5/full_0_0.1.trace",
    "Region6": "20230325/Region6/full_0_0.1.trace",
    "Region7": "20230325/Region7/full_0_0.1.trace",
}
ARMS = {"lru": {}, "fifo": {"fifo": True}}
WORKERS = 6


def check_ready(pkg, run_name):
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = simrun.integrity.check_seal(pkg)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + ", ".join(changed))
    out_dir = os.path.join(pkg, "results", run_name)
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite existing results/{run_name}")
    return out_dir


def main(run_name):
    out_dir = check_ready(simrun.PKG, run_name)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    jobs = [(t, a) for t in COHORT for a in ARMS]
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futs = {(t, a): pool.submit(simrun.run_one, os.path.join(out_dir, f"{t}-{a}"), COHORT[t], ARMS[a], 1800)
                for t, a in jobs}
        results = {}
        for key, fut in futs.items():
            receipt, summary = fut.result()
            results[key] = (receipt, summary)
            simrun.integrity.append_progress(progress, {"trace": key[0], "arm": key[1], "returncode": receipt["returncode"],
                                                        "seconds": receipt["seconds"], "summary": summary})
    complete = all(r[0]["returncode"] == 0 and r[1] for r in results.values())
    record = {"run": run_name, "complete": complete,
              "runs": {f"{t}-{a}": {"returncode": r[0]["returncode"], "seconds": r[0]["seconds"], "summary": r[1]}
                       for (t, a), r in results.items()}}
    if complete:
        record["analysis"] = analysis.classify({t: {a: results[(t, a)][1] for a in ARMS} for t in COHORT})
    with simrun.integrity.open_new(os.path.join(out_dir, "extension.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record.get("analysis", record), indent=1))
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "extension-run1"))
