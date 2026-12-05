"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []
    claims = {c["id"]: c for c in project_data.load("claims.json")["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    fresh = project_data.build()
    for key in ("traces", "summary", "package_version", "schema"):
        if data.get(key) != fresh.get(key):
            problems.append(f"{key} differs from a fresh projection of results/")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
