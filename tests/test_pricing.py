import pytest

from app.pricing import Usage, estimate_experiment_cost, usage_cost, usage_from_sdk
from tests.fakes import B


def test_usage_cost_short_and_long_prompt():
    assert usage_cost(Usage(23_213, 900, 1)) == pytest.approx(0.0127713)
    assert usage_cost(Usage(120_000, 1_000, 2)) == pytest.approx(0.0825)


def test_estimate_experiment_cost():
    assert estimate_experiment_cost(10) == pytest.approx(9.417)  # 570 con búsqueda + 20 SB
    assert estimate_experiment_cost(0) == pytest.approx(6.942)  # modo estudio: top 5


def test_usage_adds():
    assert Usage(1, 2, 3) + Usage(10, 20, 30) == Usage(11, 22, 33)


def test_usage_from_sdk_sums_cache_and_reads_searches():
    u = B(input_tokens=100, output_tokens=50, cache_creation_input_tokens=20, cache_read_input_tokens=3,
          server_tool_use=B(web_search_requests=2))
    assert usage_from_sdk(u) == Usage(123, 50, 2)


def test_usage_from_sdk_tolerates_missing_and_none():
    assert usage_from_sdk(B(input_tokens=None, output_tokens=7)) == Usage(0, 7, 0)
    assert usage_from_sdk(B(input_tokens=5, output_tokens=6, server_tool_use=None)) == Usage(5, 6, 0)
    assert usage_from_sdk(B(input_tokens=5, output_tokens=6, server_tool_use=B(web_search_requests=None))) == Usage(5, 6, 0)
