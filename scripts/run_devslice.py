"""Development slice (Region1 only, before the seal): LRU rerun for the precision floor and one FIFO run."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simrun  # noqa: E402

ARMS = {"lru-rerun": {}, "fifo": {"fifo": True}}

if __name__ == "__main__":
    base = os.path.join(simrun.PKG, "results", "devslice")
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = {arm: pool.submit(simrun.run_one, os.path.join(base, f"region1-{arm}"),
                                 "201910/Region1/full_0_0.1.trace", ov) for arm, ov in ARMS.items()}
        out = {}
        for arm, fut in futs.items():
            receipt, summary = fut.result()
            out[arm] = {"returncode": receipt["returncode"], "seconds": receipt["seconds"], "summary": summary}
    with simrun.integrity.open_new(os.path.join(base, "devslice.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
