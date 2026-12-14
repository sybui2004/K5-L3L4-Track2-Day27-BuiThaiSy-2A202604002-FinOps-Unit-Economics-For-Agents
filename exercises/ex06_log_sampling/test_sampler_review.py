"""Test bổ sung từ review PR #1: quyết định giữ trace chỉ tính một lần mỗi trace."""
from _loader import load_impl

m = load_impl("ex06_log_sampling", "sampler")


def test_apply_policy_evaluates_must_keep_once_per_trace(monkeypatch):
    traces = m.generate_traces(n=50)
    expected = m.apply_policy(traces)
    calls = []
    original = m.must_keep_trace
    monkeypatch.setattr(m, "must_keep_trace", lambda t: calls.append(t["trace_id"]) or original(t))
    assert m.apply_policy(traces) == expected
    assert len(calls) == len(traces)
