import json

import pytest

from app.arms import baseline_arms
from app.engine import ReplayEngine, RunRequest, RunResult
from app.pricing import Usage
from scripts.export_replay import export_replay

pytestmark = pytest.mark.db


def _result(text: str, cost: float = 0.0152) -> RunResult:
    return RunResult(
        text=text, results=[{"search": 0, "pos": 0, "url": "https://g2.com/x", "domain": "g2.com", "title": "ñ"}],
        cited=[{"url": "https://g2.com/x", "domain": "g2.com", "title": "ñ"}],
        usage=Usage(1000, 100, 1), cost_usd=cost, stop_reason="end_turn", search_errors=["too_many_requests"])


async def test_export_replay_roundtrip(store, exp, tmp_path):
    await store.ensure_arms(exp, baseline_arms(3, 0)[:1])
    brands = [{"brand": "monday", "label": "recommended"}]
    await store.finish_run(f"{exp}|B0|0", _result("primera ñandú"), brands, 0.0004)
    await store.finish_run(f"{exp}|B0|1", _result("segunda"), [{"brand": "hubspot", "label": "conditional"}], 0.0)
    await store.fail_run(f"{exp}|B0|2", "boom", 0.01)
    out = tmp_path / "demo.jsonl"

    assert await export_replay(store, exp, out) == 2

    lines = out.read_text(encoding="utf-8").split("\n")
    assert len(lines) == 3 and lines[2] == ""  # dos registros y el salto final
    first = json.loads(lines[0])
    assert first["query"] == "best crm?" and first["arm_code"] == "B0" and first["idx"] == 0
    assert first["result"]["usage"] == {"input_tokens": 1000, "output_tokens": 100, "searches": 1}
    assert first["result"]["search_errors"] == ["too_many_requests"]
    assert first["result"]["cost_usd"] == pytest.approx(0.0156)

    engine = ReplayEngine.from_jsonl(out)
    r0 = await engine.run(RunRequest("best crm?", "B0", 0))
    r1 = await engine.run(RunRequest("best crm?", "B0", 1))
    assert (r0.text, r0.brands) == ("primera ñandú", brands)
    assert (r1.text, r1.brands) == ("segunda", [{"brand": "hubspot", "label": "conditional"}])
    assert r0.results[0]["url"] == "https://g2.com/x" and r0.cited and r0.stop_reason == "end_turn"
    # la corrida fallida no se exportó: el idx 2 da vuelta a la primera grabación (módulo 2)
    assert (await engine.run(RunRequest("best crm?", "B0", 2))).text == "primera ñandú"

    assert json.loads((tmp_path / "demo.json").read_text(encoding="utf-8")) == {
        "query": "best crm?", "brand": "monday", "brand_aliases": ["monday.com"],
        "competitors": ["HubSpot"], "sources": ["g2.com"]}


async def test_export_replay_survives_unicode_line_separators(store, exp, tmp_path):
    odd = "uno\u2028dos\u2029tres\u0085cuatro"
    await store.ensure_arms(exp, baseline_arms(1, 0)[:1])
    res = _result(odd)
    res.results[0]["title"] = odd
    await store.finish_run(f"{exp}|B0|0", res, [{"brand": "monday", "label": "recommended"}], 0.0)
    await store.set_status(exp, "done")
    out = tmp_path / "demo.jsonl"

    assert await export_replay(store, exp, out) == 1

    assert out.read_bytes().isascii()  # escapes \uXXXX: ningún separador de línea crudo en el archivo
    r = await ReplayEngine.from_jsonl(out).run(RunRequest("best crm?", "B0", 0))
    assert r.text == odd and r.results[0]["title"] == odd


async def test_export_replay_missing_experiment(store, tmp_path):
    with pytest.raises(ValueError, match="999"):
        await export_replay(store, 999, tmp_path / "x.jsonl")
