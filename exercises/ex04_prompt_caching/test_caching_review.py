"""Test bổ sung từ review PR #1: giá long-context phải khớp với ledger bài 1."""
import pytest

from _loader import load_impl

m = load_impl("ex04_prompt_caching", "caching")
ledger = load_impl("ex01_unit_economics", "cost_calculator")
HAIKU = "claude-haiku-5-5"


def test_long_context_no_cache_matches_ledger():
    got = m.expected_request_cost(HAIKU, 100_000, 1, 100)
    want = ledger.request_cost(HAIKU, ledger.Usage(uncached_input=100_001, output=100))
    assert got == pytest.approx(want) == pytest.approx(0.0502505)


def test_long_context_cached_matches_ledger():
    # hit_rate=0: toàn bộ prefix ghi cache, prompt vẫn vượt ngưỡng long-context
    got = m.expected_request_cost(HAIKU, 100_000, 1, 100, hit_rate=0.0)
    want = ledger.request_cost(HAIKU, ledger.Usage(cache_write=100_000, uncached_input=1, output=100))
    assert got == pytest.approx(want)


def test_at_threshold_keeps_normal_price():
    assert m.expected_request_cost(HAIKU, 99_999, 1, 0) == pytest.approx(100_000 * 0.10 / 1e6)
