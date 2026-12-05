"""Separate validator for the FIFO against LRU extension.

Reads only raw run outputs (config.json, receipt.json.gz, the simulator's cache_perf and stats files,
progress.jsonl, extension.json) and constants taken from PROTOCOL.md. Imports nothing from scripts/.

  python3 -B validate/validate_extension.py check extension-run1
  python3 -B validate/validate_extension.py rerun extension-run1 extension-rerun1
"""
import copy
import glob
import gzip
import hashlib
import json
import lzma
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACES = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "baleen24", "tectonic")

COHORT = {
    "Region2": "201910/Region2/full_0_0.1.trace",
    "Region3": "201910/Region3/full_0_0.1.trace",
    "Region4": "202110/Region4/full_0_0.1.trace",
    "Region5": "20230325/Region5/full_0_0.1.trace",
    "Region6": "20230325/Region6/full_0_0.1.trace",
    "Region7": "20230325/Region7/full_0_0.1.trace",
}
DEV_SLICE = {"Region1": "201910/Region1/full_0_0.1.trace"}
ARMS = ("lru", "fifo")
TARGET = 1.0
MARGIN = 0.5
WRITE_BOUND = 0.05
STATS_START = 86400.0
LOG_INTERVAL = 600.0
RERUN_TOL = 0.001
SUMMARY_KEYS = ("PeakServiceTimeSavedRatio1", "ServiceTimeSavedRatio1", "FlashWriteRate", "IOPSSavedRatio",
                "PeakServiceTimeUsed1")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_run(run_name):
    """Load one run directory into a plain dict, keeping only the fields the checks use."""
    root = os.path.join(PKG, "results", run_name)
    files = {}
    bundle = {"run": run_name, "runs": {}}
    path = os.path.join(root, "extension.json")
    files[os.path.relpath(path, PKG)] = sha256(path)
    with open(path) as f:
        bundle["record"] = json.load(f)
    path = os.path.join(root, "progress.jsonl")
    files[os.path.relpath(path, PKG)] = sha256(path)
    with open(path) as f:
        bundle["progress"] = [json.loads(line) for line in f if line.strip()]
    for run_dir in sorted(glob.glob(os.path.join(root, "*-*"))):
        if not os.path.isdir(run_dir):
            continue
        key = os.path.basename(run_dir)
        entry = {}
        with open(os.path.join(run_dir, "config.json")) as f:
            entry["config"] = json.load(f)
        with gzip.open(os.path.join(run_dir, "receipt.json.gz"), "rt") as f:
            receipt = json.load(f)
        entry["receipt"] = {"returncode": receipt.get("returncode"), "timed_out": receipt.get("timed_out"),
                            "input_sha256": receipt.get("input_sha256", {}),
                            "streamed": "Streaming " in (receipt.get("stdout") or "")}
        perf = glob.glob(os.path.join(run_dir, "out", "*", "*_cache_perf.txt.lzma"))
        stats = glob.glob(os.path.join(run_dir, "out", "*", "*_cache_perf.txt.stats.lzma"))
        entry["n_perf_files"] = len(perf)
        if len(perf) == 1 and len(stats) == 1:
            for p in perf + stats:
                files[os.path.relpath(p, PKG)] = sha256(p)
            with lzma.open(perf[0], "rt") as f:
                data = json.load(f)
            entry["perf_file"] = os.path.relpath(perf[0], run_dir)
            entry["options"] = {k: data["options"].get(k) for k in ("tracefile", "fifo", "stats_start", "log_interval")}
            entry["results"] = {k: data["results"][k] for k in SUMMARY_KEYS}
            entry["totals"] = {k: data["stats"][k] for k in ("service_time_used", "service_time_nocache")}
            with lzma.open(stats[0], "rt") as f:
                batches = json.load(f)["batches"]
            entry["windows"] = {k: batches[k] for k in ("time_elapsed_phy", "service_time_used_stats",
                                                        "service_time_nocache_stats")}
        bundle["runs"][key] = entry
    bundle["files"] = files
    return bundle


def per_window(cumulative):
    return [cumulative[0]] + [cumulative[i] - cumulative[i - 1] for i in range(1, len(cumulative))]


def peak_load(entry):
    """100 x max window disk-head time with cache / max window disk-head time without cache, windows ending at or after day 1."""
    w = entry["windows"]
    t = w["time_elapsed_phy"]
    used = per_window(w["service_time_used_stats"])
    nocache = per_window(w["service_time_nocache_stats"])
    keep = [i for i in range(len(t)) if t[i] >= STATS_START]
    peak_used = max(used[i] for i in keep)
    peak_nocache = max(nocache[i] for i in keep)
    return 100.0 * peak_used / peak_nocache, peak_used


def classify(d, write_gap, fifo_lower):
    if any(fifo_lower[t] and abs(write_gap[t]) > WRITE_BOUND for t in d):
        return "inconclusive"
    if all(v >= TARGET for v in d.values()):
        return "supports"
    if all(v <= -TARGET for v in d.values()):
        return "contradicts"
    if all(abs(v) < MARGIN for v in d.values()):
        return "tie"
    return "inconclusive"


def validate(bundle):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {f"{t}-{a}" for t in COHORT for a in ARMS}
    found = set(bundle["runs"])
    check("cohort membership: run directories are the 6 evaluation traces x 2 arms", found == expected,
          f"{len(found)} of {len(expected)} expected; missing {sorted(expected - found)}; extra {sorted(found - expected)}")
    check("split: dev slice Region1 absent from run directories and record",
          not any(k.startswith(tuple(DEV_SLICE)) for k in found | set(bundle["record"].get("runs", {}))
                  | set(bundle["record"].get("analysis", {}).get("per_trace", {}))))
    record = bundle["record"]
    check("record membership: extension.json runs", set(record.get("runs", {})) == expected,
          f"{len(record.get('runs', {}))} of 12")
    analysis = record.get("analysis", {})
    check("record membership: analysis per_trace and n_traces",
          set(analysis.get("per_trace", {})) == set(COHORT) and analysis.get("n_traces") == len(COHORT),
          f"{len(analysis.get('per_trace', {}))} traces, n_traces={analysis.get('n_traces')}")
    check("record complete flag", record.get("complete") is True)

    pairs = [(p.get("trace"), p.get("arm")) for p in bundle["progress"]]
    check("progress.jsonl: each trace and arm once", len(pairs) == 12 and {f"{t}-{a}" for t, a in pairs} == expected,
          f"{len(pairs)} lines, {len(set(pairs))} distinct")
    prog_ok = all(p.get("returncode") == 0 and p.get("summary") == record.get("runs", {}).get(f"{p['trace']}-{p['arm']}", {}).get("summary")
                  for p in bundle["progress"])
    check("progress.jsonl summaries equal extension.json summaries, returncode 0", prog_ok)

    trace_hash = {}
    for label, rel in {**COHORT, **DEV_SLICE}.items():
        path = os.path.join(TRACES, rel)
        trace_hash[label] = sha256(path) if os.path.exists(path) else None
    check("split: dev slice trace hash differs from every cohort trace hash",
          trace_hash["Region1"] is not None and trace_hash["Region1"] not in [trace_hash[t] for t in COHORT])

    peaks, used_peaks = {}, {}
    for key in sorted(expected & found):
        trace, arm = key.split("-")
        e = bundle["runs"][key]
        cfg = e["config"]
        check(f"{key}: config trace and arm flag", cfg.get("trace") == f"data/tectonic/{COHORT[trace]}"
              and cfg.get("fifo") is (arm == "fifo"), f"trace={cfg.get('trace')} fifo={cfg.get('fifo')}")
        if "results" not in e:
            check(f"{key}: exactly one cache_perf and one stats file", False, f"{e['n_perf_files']} cache_perf files")
            continue
        opt = e["options"]
        check(f"{key}: simulator options echo config", opt["tracefile"] == cfg.get("trace") and opt["fifo"] is cfg.get("fifo")
              and opt["stats_start"] == STATS_START and opt["log_interval"] == LOG_INTERVAL, json.dumps(opt))
        r = e["receipt"]
        trace_path = os.path.join(TRACES, COHORT[trace])
        input_hashes = [v for k, v in r["input_sha256"].items() if k.endswith(COHORT[trace])]
        check(f"{key}: receipt returncode 0, no timeout, input hash equals trace file",
              r["returncode"] == 0 and not r["timed_out"] and input_hashes == [trace_hash[trace]],
              f"returncode={r['returncode']} trace={trace_path}")
        w = e["windows"]
        series = (w["time_elapsed_phy"], w["service_time_used_stats"], w["service_time_nocache_stats"])
        monotone = all(all(s[i] <= s[i + 1] for i in range(len(s) - 1)) for s in series)
        strictly_time = all(w["time_elapsed_phy"][i] < w["time_elapsed_phy"][i + 1] for i in range(len(series[0]) - 1))
        check(f"{key}: window counters cumulative and time ordered", monotone and strictly_time and len(set(map(len, series))) == 1,
              f"{len(series[0])} windows")
        load, used = peak_load(e)
        peaks[key], used_peaks[key] = load, used
        res = e["results"]
        check(f"{key}: recomputed peak load equals simulator PeakServiceTimeSavedRatio1",
              abs(load - 100.0 * (1.0 - res["PeakServiceTimeSavedRatio1"])) < 1e-9 and abs(used - res["PeakServiceTimeUsed1"]) < 1e-9,
              f"recomputed {load:.6f} points")
        tot = e["totals"]
        check(f"{key}: mean DT saved equals 1 - used / no-cache totals",
              abs((1.0 - tot["service_time_used"] / tot["service_time_nocache"]) - res["ServiceTimeSavedRatio1"]) < 1e-9)
        summary = record.get("runs", {}).get(key, {}).get("summary") or {}
        check(f"{key}: extension.json summary equals raw simulator results",
              all(summary.get(k) == res[k] for k in SUMMARY_KEYS) and summary.get("file") == e["perf_file"])

    d, gap, fifo_lower, mean_lower, write_more = {}, {}, {}, {}, {}
    complete = len(peaks) == 12
    if complete:
        runs = bundle["runs"]
        for t in COHORT:
            d[t] = peaks[f"{t}-fifo"] - peaks[f"{t}-lru"]
            w_l, w_f = runs[f"{t}-lru"]["results"]["FlashWriteRate"], runs[f"{t}-fifo"]["results"]["FlashWriteRate"]
            gap[t] = (w_f - w_l) / w_l
            fifo_lower[t] = d[t] < 0
            write_more[t] = w_f > w_l
            mean_lower[t] = runs[f"{t}-fifo"]["results"]["ServiceTimeSavedRatio1"] < runs[f"{t}-lru"]["results"]["ServiceTimeSavedRatio1"]
            rep = analysis.get("per_trace", {}).get(t, {})
            check(f"{t}: d recomputed equals reported diff_points", abs(d[t] - rep.get("diff_points", float("nan"))) < 1e-9,
                  f"recomputed {d[t]:+.6f}, reported {rep.get('diff_points')}")
            check(f"{t}: write gap recomputed equals reported", abs(gap[t] - rep.get("write_rate_rel_gap", float("nan"))) < 1e-12,
                  f"recomputed {gap[t]:+.6f}")
        verdict = classify(d, gap, fifo_lower)
        check("verdict recomputed from PROTOCOL.md decision rule equals reported", verdict == analysis.get("verdict"),
              f"recomputed {verdict}, reported {analysis.get('verdict')}")
        n_write = sum(write_more.values())
        check("mechanism count recomputed equals reported", n_write == analysis.get("mechanism_fifo_writes_more")
              and (n_write >= 5) == analysis.get("mechanism_check_passed"), f"{n_write} of 6")
        check("sign test floor 2 x 0.5^6", abs(2 * 0.5 ** 6 - analysis.get("sign_test_two_sided_p_if_unanimous", -1)) < 1e-15)
    counts = {
        "traces_at_target": sum(v >= TARGET for v in d.values()),
        "positive": sum(v > 0 for v in d.values()), "zero": sum(v == 0 for v in d.values()),
        "negative": sum(v < 0 for v in d.values()),
        "fifo_writes_more": sum(write_more.values()), "fifo_mean_dt_saved_lower": sum(mean_lower.values()),
        "confound_traces": sorted(t for t in d if fifo_lower[t] and abs(gap[t]) > WRITE_BOUND),
        "n_traces": len(d),
    }
    passed = all(c["ok"] for c in checks) and complete
    return {"passed": passed, "checks": checks, "peaks": peaks, "d": d, "write_gap": gap, "counts": counts,
            "verdict": classify(d, gap, fifo_lower) if complete else None}


def corruptions(bundle):
    def swap_d(b):
        pt = b["record"]["analysis"]["per_trace"]
        pt["Region3"]["diff_points"], pt["Region5"]["diff_points"] = pt["Region5"]["diff_points"], pt["Region3"]["diff_points"]

    def reverse_windows(b):
        w = b["runs"]["Region6-lru"]["windows"]
        for k in w:
            w[k] = w[k][::-1]

    def score_reported(b):
        b["record"]["runs"]["Region4-fifo"]["summary"]["PeakServiceTimeSavedRatio1"] += 0.001

    def score_raw(b):
        w = b["runs"]["Region7-fifo"]["windows"]["service_time_used_stats"]
        i = max(range(len(w)), key=lambda j: w[j])
        w[i] += 50.0

    def drop_trace(b):
        for a in ARMS:
            b["runs"].pop(f"Region7-{a}")
            b["record"]["runs"].pop(f"Region7-{a}")
        b["record"]["analysis"]["per_trace"].pop("Region7")
        b["progress"] = [p for p in b["progress"] if p["trace"] != "Region7"]

    def swap_in_dev_slice(b):
        for a in ARMS:
            b["runs"][f"Region1-{a}"] = b["runs"].pop(f"Region7-{a}")
        b["record"]["analysis"]["per_trace"]["Region1"] = b["record"]["analysis"]["per_trace"].pop("Region7")

    def flip_arm_labels(b):
        runs = b["record"]["runs"]
        runs["Region5-lru"], runs["Region5-fifo"] = runs["Region5-fifo"], runs["Region5-lru"]

    def flip_verdict(b):
        b["record"]["analysis"]["verdict"] = "supports"

    tests = [("reorder: swap reported d of Region3 and Region5", swap_d),
             ("reorder: reverse window order in Region6-lru stats", reverse_windows),
             ("score change: +0.001 on reported Region4-fifo peak saved ratio", score_reported),
             ("score change: +50 s in one raw Region7-fifo window", score_raw),
             ("membership change: drop Region7", drop_trace),
             ("membership change: Region7 relabelled as dev slice Region1", swap_in_dev_slice),
             ("label flip: swap lru and fifo records for Region5", flip_arm_labels),
             ("label flip: verdict changed to supports", flip_verdict)]
    out = []
    for name, fn in tests:
        b = copy.deepcopy(bundle)
        fn(b)
        res = validate(b)
        failed = [c["name"] for c in res["checks"] if not c["ok"]]
        out.append({"name": name, "rejected": not res["passed"], "failed_checks": failed[:4]})
    return out


def write_new(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def cmd_check(run_name):
    bundle = load_run(run_name)
    res = validate(bundle)
    tests = corruptions(bundle)
    out = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "run": f"results/{run_name}",
        "inputs": bundle["files"],
        "passed": res["passed"] and all(t["rejected"] for t in tests),
        "checks": res["checks"],
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": {t: round(v, 6) for t, v in res["d"].items()},
            "peak_load_points": {k: round(v, 6) for k, v in sorted(res["peaks"].items())},
            "write_rate_rel_gap": {t: round(v, 6) for t, v in res["write_gap"].items()},
            "counts": res["counts"],
            "verdict": res["verdict"],
        },
        "definition": "peak load = 100 x max over 10-minute windows ending at or after 86,400 s of per-window "
                      "service_time_used / the same maximum of service_time_nocache; d = FIFO minus LRU",
    }
    write_new(os.path.join(PKG, "results", f"{run_name}-validation.json"), out)
    n_ok = sum(c["ok"] for c in res["checks"])
    print(f"{run_name}: {n_ok} of {len(res['checks'])} checks ok; {sum(t['rejected'] for t in tests)} of {len(tests)} "
          f"corruptions rejected; verdict {res['verdict']}; passed {out['passed']}")
    return 0 if out["passed"] else 1


def cmd_rerun(first, second):
    a, b = load_run(first), load_run(second)
    ra, rb = validate(a), validate(b)
    differences = []
    compared = []
    for key in sorted(set(ra["peaks"]) | set(rb["peaks"])):
        compared.append(f"peak_load_points.{key}")
        pa, pb = ra["peaks"].get(key), rb["peaks"].get(key)
        if pa is None or pb is None or abs(pa - pb) > RERUN_TOL:
            differences.append({"field": f"peak_load_points.{key}", "first": pa, "rerun": pb})
    exact = {}
    for key in sorted(set(a["runs"]) & set(b["runs"])):
        for k in SUMMARY_KEYS:
            va, vb = a["runs"][key].get("results", {}).get(k), b["runs"][key].get("results", {}).get(k)
            exact[f"{key}.{k}"] = va == vb
    compared.append("verdict")
    if ra["verdict"] != rb["verdict"]:
        differences.append({"field": "verdict", "first": ra["verdict"], "rerun": rb["verdict"]})
    compared.append("counts")
    if ra["counts"] != rb["counts"]:
        differences.append({"field": "counts", "first": ra["counts"], "rerun": rb["counts"]})
    streamed = sorted(k for k, e in b["runs"].items() if e["receipt"]["streamed"])
    out = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); runner under python3 -B "
                       "with PYTHONDONTWRITEBYTECODE=1, simulator under python -B; the 6 cohort parsed-trace pickles "
                       "in /tmp were deleted before the start so every simulation parsed its trace from the raw file",
        "commands": ["cd ../../toolkit && env PYTHONDONTWRITEBYTECODE=1 "
                     "python3 -m prt heavy -- python3 -B ../../projects/"
                     f"study-085/scripts/run_extension.py {second}",
                     f"python3 -B validate/validate_extension.py rerun {first} {second}"],
        "first_run": f"results/{first}", "rerun": f"results/{second}",
        "compared": compared,
        "excluded_fields": ["seconds", "stdout", "stderr", "timestamps"],
        "tolerances": {"peak_load_points": RERUN_TOL, "verdict": "exact", "counts": "exact"},
        "rerun_streamed_from_pickle": streamed,
        "rerun_validation_passed": rb["passed"],
        "raw_results_bit_identical": f"{sum(exact.values())} of {len(exact)}",
        "max_abs_peak_difference_points": max((abs(ra["peaks"][k] - rb["peaks"][k]) for k in set(ra["peaks"]) & set(rb["peaks"])), default=None),
        "verdict": {"first": ra["verdict"], "rerun": rb["verdict"]},
        "matched": not differences and rb["passed"] and len(rb["peaks"]) == 12,
        "differences": differences,
    }
    write_new(os.path.join(PKG, "results", "rerun.json"), out)
    print(json.dumps({k: out[k] for k in ("matched", "raw_results_bit_identical", "max_abs_peak_difference_points",
                                          "verdict", "rerun_streamed_from_pickle", "differences")}))
    return 0 if out["matched"] else 1


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(cmd_check(sys.argv[2]))
    if len(sys.argv) >= 4 and sys.argv[1] == "rerun":
        sys.exit(cmd_rerun(sys.argv[2], sys.argv[3]))
    sys.exit(__doc__)
