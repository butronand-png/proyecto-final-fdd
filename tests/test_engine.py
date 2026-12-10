import json
import logging

import pytest

from app.config import Settings
from app.engine import ClaudeEngine, ReplayEngine, ReplayMiss, RunRequest, RunResult, make_engine
from app.pricing import Usage, usage_cost
from tests.fakes import B, fake_client, fake_message


def _engine(client):
    return ClaudeEngine(client, model="claude-haiku-5-5", tool_version="web_search_20260318", max_uses=5, max_tokens=4096)


async def test_follows_pause_turn_and_parses_everything():
    first = fake_message([B(type="server_tool_use"),
                          B(type="web_search_tool_result", content=[
                              B(url="https://www.g2.com/categories/crm", title="Best CRM", page_age=None),
                              B(url="https://reddit.com/r/crm", title="r/crm", page_age=None)])],
                         "pause_turn", searches=1)
    second = fake_message([B(type="text", text="Try HubSpot.",
                             citations=[B(url="https://www.g2.com/categories/crm", title="Best CRM")])],
                          "end_turn", inp=3000, out=400)
    client = fake_client([first, second])
    r = await _engine(client).run(RunRequest("best crm?", "SRC:g2.com", 0, ("g2.com", "www.g2.com"), True))
    assert [x["domain"] for x in r.results] == ["g2.com", "reddit.com"]
    assert r.cited == [{"url": "https://www.g2.com/categories/crm", "domain": "g2.com", "title": "Best CRM"}]
    assert r.usage == Usage(4000, 600, 1)
    assert r.cost_usd == pytest.approx(4000 * 0.10e-6 + 600 * 0.50e-6 + 0.01)
    assert (r.text, r.stop_reason) == ("Try HubSpot.", "end_turn")
    call = client.messages.calls[0]
    assert call["tools"] == [{"type": "web_search_20260318", "name": "web_search", "max_uses": 5,
                              "allowed_callers": ["direct"], "blocked_domains": ["g2.com", "www.g2.com"]}]
    assert call["max_tokens"] == 4096 and "system" not in call and "temperature" not in call
    assert client.messages.calls[1]["messages"][1]["role"] == "assistant"


async def test_no_search_sends_no_tools():
    client = fake_client([fake_message([B(type="text", text="HubSpot", citations=None)], "end_turn")])
    await _engine(client).run(RunRequest("q", "SB", 0, (), False))
    assert "tools" not in client.messages.calls[0]


async def test_search_error_is_recorded():
    client = fake_client([fake_message([B(type="web_search_tool_result", content=B(error_code="too_many_requests"))], "end_turn")])
    r = await _engine(client).run(RunRequest("q", "B0", 0))
    assert r.search_errors == ["too_many_requests"] and r.results == []


async def test_replay_cycles_indexes_and_misses(tmp_path):
    def rec(i):
        res = RunResult(text=f"t{i}", results=[], cited=[], usage=Usage(), cost_usd=0.0, stop_reason="end_turn",
                        brands=[{"brand": "hubspot", "raw": "HubSpot", "label": "recommended", "rank": 1}])
        return {"query": "q", "arm_code": "B0", "idx": i, "result": res.to_json()}
    p = tmp_path / "r.jsonl"
    p.write_text("\n".join(json.dumps(rec(i)) for i in range(2)))
    eng = ReplayEngine.from_jsonl(p)
    r = await eng.run(RunRequest("q", "B0", 3))
    assert r.text == "t1" and r.brands[0]["brand"] == "hubspot"
    with pytest.raises(ReplayMiss):
        await eng.run(RunRequest("q", "SRC:x.com", 0))


async def test_replay_reads_lines_with_unicode_line_separators(tmp_path):
    # U+2028, U+2029 y U+0085 sin escapar son válidos dentro de un JSON, pero str.splitlines() corta ahí.
    odd = "a\u2028b\u2029c\u0085d"
    res = RunResult(text=odd, results=[{"search": 0, "pos": 0, "url": "https://g2.com/x", "domain": "g2.com",
                                        "title": odd}], cited=[], usage=Usage(), cost_usd=0.0, stop_reason="end_turn")
    p = tmp_path / "r.jsonl"
    rec = {"query": "q", "arm_code": "B0", "idx": 0, "result": res.to_json()}
    p.write_text("\n" + json.dumps(rec, ensure_ascii=False) + "\n\n", encoding="utf-8")
    r = await ReplayEngine.from_jsonl(p).run(RunRequest("q", "B0", 0))
    assert r.text == odd and r.results[0]["title"] == odd


async def test_two_pauses_keep_every_paused_response_in_order():
    p1 = fake_message([B(type="server_tool_use", id="a")], "pause_turn")
    p2 = fake_message([B(type="server_tool_use", id="b")], "pause_turn")
    done = fake_message([B(type="text", text="ok", citations=None)], "end_turn")
    client = fake_client([p1, p2, done])
    r = await _engine(client).run(RunRequest("q", "B0", 0))
    assert r.stop_reason == "end_turn"
    third = client.messages.calls[2]["messages"]
    assert [m["role"] for m in third] == ["user", "assistant", "assistant"]
    assert third[1]["content"] is p1.content and third[2]["content"] is p2.content
    # cada llamada guarda lo que se envió en su momento
    assert len(client.messages.calls[0]["messages"]) == 1
    assert len(client.messages.calls[1]["messages"]) == 2
    assert r.usage == Usage(3000, 600, 0)


async def test_gives_up_after_four_requests_still_paused():
    replies = [fake_message([B(type="server_tool_use")], "pause_turn") for _ in range(5)]
    client = fake_client(replies)
    r = await _engine(client).run(RunRequest("q", "B0", 0))
    assert len(client.messages.calls) == 4
    assert r.stop_reason == "pause_turn"


async def test_container_id_is_sent_on_later_requests_and_last_one_is_kept():
    p1 = fake_message([B(type="server_tool_use")], "pause_turn")
    p1.container = B(id="c1")
    p2 = fake_message([B(type="server_tool_use")], "pause_turn")  # sin container: se conserva c1
    done = fake_message([B(type="text", text="ok", citations=None)], "end_turn")
    client = fake_client([p1, p2, done])
    await _engine(client).run(RunRequest("q", "B0", 0))
    calls = client.messages.calls
    assert "container" not in calls[0]
    assert calls[1]["container"] == "c1" and calls[2]["container"] == "c1"


def test_make_engine_live_without_key_raises():
    s = Settings(_env_file=None, engine_mode="live", anthropic_api_key="")
    with pytest.raises(ValueError):
        make_engine(s)


def test_make_engine_live_with_key_builds_claude_engine():
    s = Settings(_env_file=None, engine_mode="live", anthropic_api_key="sk-test-not-real")
    engine = make_engine(s)
    assert isinstance(engine, ClaudeEngine) and engine.model == "claude-haiku-5-5"


def test_live_mode_refuses_an_engine_model_without_prices():
    # Los topes cuentan con los precios del modelo: sin ellos no se corre en vivo (M2). La repetición no paga nada.
    s = Settings(_env_file=None, engine_mode="live", anthropic_api_key="sk-test-not-real", engine_model="claude-opus-5-5")
    with pytest.raises(ValueError, match="No prices for the model 'claude-opus-5-5' in app/pricing.py"):
        make_engine(s)
    with pytest.raises(ValueError, match="No prices for the model 'claude-opus-5-5'"):
        ClaudeEngine(fake_client([]), model="claude-opus-5-5", tool_version="web_search_20260318", max_uses=5,
                     max_tokens=4096)
    assert isinstance(make_engine(s.model_copy(update={"engine_mode": "replay", "replay_path": "nope.jsonl"})),
                      ReplayEngine)


async def test_make_engine_replay_with_missing_file_misses(tmp_path, caplog):
    s = Settings(_env_file=None, engine_mode="replay", replay_path=str(tmp_path / "nope.jsonl"))
    with caplog.at_level(logging.WARNING):
        eng = make_engine(s)
    assert isinstance(eng, ReplayEngine)
    assert "nope.jsonl" in caplog.text
    with pytest.raises(ReplayMiss):
        await eng.run(RunRequest("q", "B0", 0))


def test_run_result_json_roundtrip():
    r = RunResult(text="t", results=[{"search": 0, "pos": 0, "url": "https://a.com/x", "domain": "a.com", "title": "A"}],
                  cited=[{"url": "https://a.com/x", "domain": "a.com", "title": "A"}], usage=Usage(10, 5, 1),
                  cost_usd=0.0123, stop_reason="end_turn", search_errors=["e"],
                  brands=[{"brand": "x", "raw": "X", "label": "recommended", "rank": 1}])
    d = json.loads(json.dumps(r.to_json()))
    assert RunResult.from_json(d) == r


async def test_long_prompt_rate_applies_per_request_not_to_the_sum():
    # Dos peticiones de 60k: ninguna pasa de 100k, aunque la suma (120k) sí.
    p1 = fake_message([B(type="server_tool_use")], "pause_turn", inp=60_000, out=1_000, searches=1)
    p2 = fake_message([B(type="text", text="ok", citations=None)], "end_turn", inp=60_000, out=1_000, searches=1)
    r = await _engine(fake_client([p1, p2])).run(RunRequest("q", "B0", 0))
    assert r.usage == Usage(120_000, 2_000, 2)
    low_rate = 2 * (60_000 * 0.10e-6 + 1_000 * 0.50e-6 + 0.01)
    assert r.cost_usd == pytest.approx(low_rate)
    assert r.cost_usd != pytest.approx(usage_cost(r.usage, "claude-haiku-5-5"))  # tarifa alta sobre la suma: 0.085


async def test_long_prompt_rate_applies_to_the_request_that_exceeds_100k():
    p1 = fake_message([B(type="server_tool_use")], "pause_turn", inp=60_000, out=0)
    p2 = fake_message([B(type="text", text="ok", citations=None)], "end_turn", inp=120_000, out=1_000)
    r = await _engine(fake_client([p1, p2])).run(RunRequest("q", "B0", 0))
    assert r.cost_usd == pytest.approx(60_000 * 0.10e-6 + 120_000 * 0.50e-6 + 1_000 * 2.50e-6)


async def test_adjacent_text_blocks_join_without_breaks():
    cite = [B(url="https://www.g2.com/x", title="G2")]
    msg = fake_message([B(type="text", text="HubSpot is ", citations=None),
                        B(type="text", text="a good CRM", citations=cite),
                        B(type="text", text=" for small teams.", citations=None)], "end_turn")
    r = await _engine(fake_client([msg])).run(RunRequest("q", "B0", 0))
    assert r.text == "HubSpot is a good CRM for small teams."
    assert [c["domain"] for c in r.cited] == ["g2.com"]


async def test_text_around_a_search_block_is_separated_by_blank_line():
    msg = fake_message([B(type="text", text="Let me check.", citations=None),
                        B(type="server_tool_use"),
                        B(type="web_search_tool_result", content=[B(url="https://a.com/x", title="A", page_age=None)]),
                        B(type="text", text="Try HubSpot.", citations=None)], "end_turn")
    r = await _engine(fake_client([msg])).run(RunRequest("q", "B0", 0))
    assert r.text == "Let me check.\n\nTry HubSpot."


async def test_text_is_not_prefixed_when_answer_starts_after_a_search_block():
    msg = fake_message([B(type="server_tool_use"),
                        B(type="web_search_tool_result", content=[]),
                        B(type="text", text="Try HubSpot.", citations=None)], "end_turn")
    r = await _engine(fake_client([msg])).run(RunRequest("q", "B0", 0))
    assert r.text == "Try HubSpot."


async def test_failure_after_a_billed_request_carries_partial_cost_and_usage():
    p1 = fake_message([B(type="server_tool_use")], "pause_turn", inp=2_000, out=100, searches=1)
    boom = RuntimeError("rate limited")
    client = fake_client([p1, boom])
    with pytest.raises(RuntimeError) as ei:
        await _engine(client).run(RunRequest("q", "B0", 0))
    assert ei.value is boom
    assert ei.value.partial_cost_usd == pytest.approx(2_000 * 0.10e-6 + 100 * 0.50e-6 + 0.01)
    assert ei.value.partial_usage == Usage(2_000, 100, 1)


async def test_failure_on_first_request_has_zero_partial_cost():
    client = fake_client([ValueError("bad")])
    with pytest.raises(ValueError) as ei:
        await _engine(client).run(RunRequest("q", "B0", 0))
    assert ei.value.partial_cost_usd == 0.0 and ei.value.partial_usage == Usage()


def test_only_live_engine_charges():
    assert ClaudeEngine.charges is True and ReplayEngine.charges is False
