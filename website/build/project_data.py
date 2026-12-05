"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Per-trace values come from results/extension-run1-validation.json (the separately written validator's recomputation).
Each formatted string must already appear in the display_values of the claim that states it, so the page can only
show numbers that claims.json carries.
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
TRACES = ["Region2", "Region3", "Region4", "Region5", "Region6", "Region7"]
TARGET = 1.0


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def fmt_pct(x):
    return f"{x:.3f}%"


def fmt_d(x):
    return "0.000" if x == 0 else f"{x:+.3f}"


def fmt_gap(x):
    return f"{100 * x:+.1f}%"


def trace_rows(rec, confound):
    rows = []
    for t in TRACES:
        d = rec["primary_endpoint"][t]
        status = "at target" if d >= TARGET else ("confound" if t in confound else "below floor")
        rows.append({
            "trace": t,
            "lru": fmt_pct(rec["peak_load_points"][f"{t}-lru"]),
            "fifo": fmt_pct(rec["peak_load_points"][f"{t}-fifo"]),
            "d": fmt_d(d),
            "write_gap": fmt_gap(rec["write_rate_rel_gap"][t]),
            "status": status,
            "claim_ids": ["C2", "C3", "C7"] + (["C6"] if status == "confound" else ["C5"]),
        })
    return rows


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}
    rec = load("results/extension-run1-validation.json")["recomputed"]
    rows = trace_rows(rec, rec["counts"]["confound_traces"])
    for r in rows:
        assert r["lru"] in by_id["C3"]["display_values"] and r["fifo"] in by_id["C3"]["display_values"], r
        assert r["d"].lstrip("+-") in by_id["C2"]["display_values"], r
        assert r["write_gap"].lstrip("+") in by_id["C7"]["display_values"], r
    counts = rec["counts"]
    assert str(counts["traces_at_target"]) in by_id["C1"]["display_values"] and str(counts["n_traces"]) in by_id["C1"]["display_values"]
    summary = {
        "verdict": rec["verdict"],
        "traces_at_target": counts["traces_at_target"],
        "n_traces": counts["n_traces"],
        "target_points": "1.0",
        "saved_trace": max(rows, key=lambda r: float(r["d"]))["trace"],
    }
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "traces": rows,
        "summary": summary,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
