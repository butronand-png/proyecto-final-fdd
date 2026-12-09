import json
import logging

import pytest

from app.config import Settings
from app.engine import ClaudeEngine, ReplayEngine, ReplayMiss, RunRequest, RunResult, make_engine
from app.pricing import Usage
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
    assert isinstance(make_engine(s), ClaudeEngine)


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
