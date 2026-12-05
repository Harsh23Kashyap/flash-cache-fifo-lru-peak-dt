import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import analysis  # noqa: E402
import run_extension  # noqa: E402


def _s(saved, wr):
    return {"PeakServiceTimeSavedRatio1": saved, "FlashWriteRate": wr}


def _pairs(diffs, wr_fifo=36.0):
    return {f"R{i}": {"lru": _s(0.80, 35.0), "fifo": _s(0.80 - d / 100.0, wr_fifo)} for i, d in enumerate(diffs)}


def test_supports_when_all_six_at_least_one_point():
    out = analysis.classify(_pairs([1.0, 1.5, 2, 3, 1.2, 4]))
    assert out["verdict"] == "supports" and out["mechanism_check_passed"]


def test_contradicts_tie_and_inconclusive():
    assert analysis.classify(_pairs([-1.1] * 6, wr_fifo=35.5))["verdict"] == "contradicts"
    assert analysis.classify(_pairs([0.1, -0.2, 0.4, -0.4, 0, 0.3]))["verdict"] == "tie"
    assert analysis.classify(_pairs([2, 2, 2, 2, 2, 0.5]))["verdict"] == "inconclusive"


def test_write_gap_with_lower_fifo_peak_is_inconclusive():
    assert analysis.classify(_pairs([-2.0] * 6, wr_fifo=40.0))["verdict"] == "inconclusive"


def test_sign_test_floor_for_six_units():
    assert analysis.classify(_pairs([1.0] * 6))["sign_test_two_sided_p_if_unanimous"] == pytest.approx(0.03125)


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.check_ready(str(tmp_path), "extension-run1")


def test_refuses_changed_seal_and_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("a")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="changed"):
        run_extension.check_ready(str(tmp_path), "extension-run1")
    from prt import integrity
    (tmp_path / "results" / "freeze.json").write_text(
        json.dumps({"files": {"PROTOCOL.md": integrity.sha256_file(str(tmp_path / "PROTOCOL.md"))}}))
    (tmp_path / "results" / "extension-run1").mkdir()
    with pytest.raises(SystemExit, match="overwrite"):
        run_extension.check_ready(str(tmp_path), "extension-run1")
    assert run_extension.check_ready(str(tmp_path), "extension-run2").endswith("extension-run2")
