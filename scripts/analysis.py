"""Decision rule fixed in PROTOCOL.md: per-trace FIFO minus LRU peak load, in points of the no-cache peak."""

SUPPORT = 1.0
TIE = 0.5
WRITE_GAP = 0.05
MECHANISM_MIN = 5


def peak_load_pct(summary):
    return 100.0 * (1.0 - summary["PeakServiceTimeSavedRatio1"])


def classify(pairs):
    """pairs: {trace: {"lru": summary, "fifo": summary}} with every trace present and complete."""
    rows = {}
    for trace, arms in sorted(pairs.items()):
        d = peak_load_pct(arms["fifo"]) - peak_load_pct(arms["lru"])
        wr_gap = (arms["fifo"]["FlashWriteRate"] - arms["lru"]["FlashWriteRate"]) / arms["lru"]["FlashWriteRate"]
        rows[trace] = {"diff_points": d, "write_rate_rel_gap": wr_gap}
    diffs = [r["diff_points"] for r in rows.values()]
    confounded = any(r["diff_points"] < 0 and abs(r["write_rate_rel_gap"]) > WRITE_GAP for r in rows.values())
    if confounded:
        verdict = "inconclusive"
    elif all(d >= SUPPORT for d in diffs):
        verdict = "supports"
    elif all(d <= -SUPPORT for d in diffs):
        verdict = "contradicts"
    elif all(abs(d) < TIE for d in diffs):
        verdict = "tie"
    else:
        verdict = "inconclusive"
    mech = sum(1 for r in rows.values() if r["write_rate_rel_gap"] > 0)
    return {"per_trace": rows, "verdict": verdict, "n_traces": len(rows),
            "mechanism_fifo_writes_more": mech, "mechanism_check_passed": mech >= MECHANISM_MIN,
            "sign_test_two_sided_p_if_unanimous": 2 * 0.5 ** len(rows)}
