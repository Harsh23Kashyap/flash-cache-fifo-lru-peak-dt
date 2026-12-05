"""Shared helpers: build one BCacheSim run directory and run the simulator with a receipt."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

SIM_REPO = os.path.join(ROOT, "cache", "repos", "BCacheSim-ddeb2d8")
TRACES = os.path.join(ROOT, "cache", "datasets", "baleen24", "tectonic")
PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")

# Parameter values of the authors' released RejectX example run for Region1 (artifact commit 4e3a920).
BASE_CONFIG = {
    "ram_cache": False, "ram_cache_size_gb": 10.0, "fifo": False, "lirs": False,
    "ap": "rejectx", "rejectx_ap": True, "learned_ap": False, "ram_ap_clone": False, "batch_size": 512,
    "offline_ap": False, "coinflip_ap": False, "ap_threshold": 1.0, "ap_probability": 0.508154,
    "learned_ap_filter_count": 6, "learned_size": False, "size_opt": "access", "block_level": False,
    "flip_threshold": True, "evict_by_episode": False, "prefetch_when": "never", "prefetch_range": "episode",
    "admit_only_prefetches": False, "override": False, "write_mbps": 0, "size_gb": 366.475,
    "debug": False, "profile": False, "one_chunk": False, "log_req": False, "log_prefetch": False,
    "fast": False, "ignore_existing": False, "log_interval": 600.0, "stats_start": 86400.0,
    "log_decisions": False, "log_evictions": False, "log_episodes": False, "eviction_policy": "LRU",
}


def run_one(run_dir, trace_rel, overrides=None, timeout=1500):
    """trace_rel is relative to the traces root, for example '201910/Region1/full_0_0.1.trace'."""
    os.makedirs(os.path.dirname(run_dir), exist_ok=True)
    os.mkdir(run_dir)  # fails if the run directory already exists
    os.symlink(SIM_REPO, os.path.join(run_dir, "BCacheSim"))
    os.makedirs(os.path.join(run_dir, "data"))
    os.symlink(TRACES, os.path.join(run_dir, "data", "tectonic"))
    config = dict(BASE_CONFIG, trace=f"data/tectonic/{trace_rel}", output_dir="out")
    config.update(overrides or {})
    with integrity.open_new(os.path.join(run_dir, "config.json"), "x") as f:
        json.dump(config, f, indent=1)
    env = {"PATH": "/usr/bin:/bin:/sbin", "HOME": run_dir, "PYTHONHASHSEED": "0", "LC_ALL": "C"}
    cmd = [PYTHON, "-B", "-m", "BCacheSim.cachesim.simulate_ap", "--config", "config.json"]
    receipt = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipt.json.gz"), cwd=run_dir,
                                         timeout=timeout, env=env,
                                         inputs=[os.path.join(TRACES, trace_rel)])
    return receipt, read_summary(run_dir)


def read_summary(run_dir):
    """Return the result fields used by this package from the simulator's JSON summary, or None."""
    import glob
    import lzma
    hits = sorted(glob.glob(os.path.join(run_dir, "out", "**", "*_cache_perf.txt*"), recursive=True))
    if not hits:
        return None
    path = hits[0]
    opener = lzma.open if path.endswith(".lzma") else open
    with opener(path, "rt") as f:
        data = json.load(f)
    res = data.get("results", data)
    keys = ["PeakServiceTimeSavedRatio1", "ServiceTimeSavedRatio1", "FlashWriteRate", "Write Rate (MB/s)",
            "IOPSSavedRatio", "PeakServiceTimeUsed1"]
    return {"file": os.path.relpath(path, run_dir), **{k: res[k] for k in keys if k in res}}
