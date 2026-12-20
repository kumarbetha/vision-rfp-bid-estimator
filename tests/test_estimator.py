"""Unit tests for taxonomy caching, code guardrails, and cost isolation."""

from src.estimator import estimate_bid, load_cached_taxonomy


def test_taxonomy_cache_returns_same_object() -> None:
    first = load_cached_taxonomy()
    second = load_cached_taxonomy()
    assert first is second
    assert "NRM3-HVAC-01" in first


def test_client_output_hides_internal_costs() -> None:
    out = estimate_bid([{"code": "NRM3-FIRE-02", "count": 10}], include_internal_costs=False)
    assert "internal_breakdown" not in out
    assert all("unit_cost_usd" not in item for item in out["client_line_items"])


def test_invalid_equipment_codes_are_rejected() -> None:
    out = estimate_bid([{"code": "FAKE-999", "count": 5}])
    assert out["rejected_codes"] == ["FAKE-999"]
    assert out["total_quoted_price_usd"] == 0.0
