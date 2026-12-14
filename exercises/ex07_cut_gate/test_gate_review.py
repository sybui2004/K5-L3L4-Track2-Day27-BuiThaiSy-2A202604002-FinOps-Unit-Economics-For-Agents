"""Test bổ sung từ review PR #1: mức giảm eval đúng bằng ngưỡng SLO."""
from _loader import load_impl
from common.paths import data_path

m = load_impl("ex07_cut_gate", "gate")
BASE = m.load_json(data_path("ex07_cut_gate", "baseline.json"))
SLO = m.load_json(data_path("ex07_cut_gate", "slo.json"))
CASCADE = m.load_json(data_path("ex07_cut_gate", "cut_cascade_th06.json"))


def test_eval_drop_exactly_at_slo_passes():
    # 0.92 - 0.90 = 0.020000000000000018 trong float, nhưng về nghiệp vụ là đúng 0.02
    cand = dict(CASCADE, eval_score=0.90)
    assert m.validate_cut(BASE, cand, SLO) == (True, [])


def test_eval_drop_just_over_slo_fails():
    cand = dict(CASCADE, eval_score=0.899)
    assert m.validate_cut(BASE, cand, SLO) == (False, ["eval_below_min", "eval_regression"])
