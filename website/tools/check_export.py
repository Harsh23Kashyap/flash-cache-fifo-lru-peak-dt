"""Check a trace card exported from the trace bay against the published data.

Usage: python3 website/tools/check_export.py <trace-card.json> [data.json]
Exit 0 only if the card's provenance matches data.json (package version, recomputed sha256, known claim ids)
and every trace value in it equals the published value for that trace.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
FIELDS = ("trace", "lru", "fifo", "d", "write_gap", "status", "claim_ids")


def check(card, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data.get("data_sha256"):
        problems.append("data.json does not match its own data_sha256")
    if card.get("schema") != 1 or card.get("kind") != "trace-card":
        problems.append("not a schema 1 trace card")
    if card.get("package_version") != data.get("package_version"):
        problems.append("package_version differs from data.json")
    if card.get("data_sha256") != digest:
        problems.append("data_sha256 differs from data.json")
    known = {c["id"] for c in data.get("claims", [])}
    ids = card.get("claim_ids") or []
    if not ids or not set(ids) <= known:
        problems.append(f"claim ids not all in data.json: {sorted(set(ids) - known)}")
    published = {t["trace"]: t for t in data.get("traces", [])}
    for slot in ("selected", "compare"):
        row = card.get(slot)
        if row is None and slot == "compare":
            continue
        if not isinstance(row, dict) or row.get("trace") not in published:
            problems.append(f"{slot}: unknown or missing trace")
            continue
        ref = published[row["trace"]]
        for key in FIELDS:
            if row.get(key) != ref.get(key):
                problems.append(f"{slot} {row['trace']}: {key} {row.get(key)!r} differs from published {ref.get(key)!r}")
        if not set(ref["claim_ids"]) <= set(ids):
            problems.append(f"{slot} {row['trace']}: card does not cite claims {ref['claim_ids']}")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1]) as f:
        card = json.load(f)
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    with open(data_path) as f:
        data = json.load(f)
    problems = check(card, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(sys.argv[1]))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
