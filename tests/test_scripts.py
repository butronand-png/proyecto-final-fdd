import asyncio
import json
from pathlib import Path

import pytest

import scripts.import_reports as import_reports
import scripts.launch as launch_mod
import scripts.probe_path_blocking as probe_mod
import scripts.seed_domain_pool as seed_mod
from app.config import Settings
from app.domains import Source, block_entries, registrable_domain
from app.engine import RunRequest, RunResult
from app.inputs import validate_experiment_inputs
from app.pricing import COST_RUN_SEARCH, Usage
from scripts.launch import launch
from scripts.probe_path_blocking import run_probe
from scripts.seed_domain_pool import domains_from_day1, seed
from tests.conftest import TEST_DSN

ROOT = Path(__file__).resolve().parent.parent
Q1 = "What's the best CRM for a small marketing agency?"


# --- seed_domain_pool ---

def _write_jsonl(path, records):
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")


def test_domains_from_day1_collapses_and_sorts(tmp_path):
    f = tmp_path / "c.jsonl"
    _write_jsonl(f, [
        {"results": []},
        {"results": [{"url": "https://www.g2.com/a"}, {"url": "https://g2.com/b"}, {"url": "https://blog.hubspot.com/x"}]},
        {"results": [{"url": "https://www.hubspot.com/y"}, {"url": ""}, {"url": "https://capterra.com"}]},
        {"key": "sin resultados"},
        {"results": None},
    ])
    assert domains_from_day1(f) == ["capterra.com", "g2.com", "hubspot.com"]


def test_committed_domain_pool_file():
    lines = (ROOT / "data" / "domain_pool.txt").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 361 and len(set(lines)) == 361
    assert all(line == registrable_domain(line) for line in lines)
    assert lines == sorted(lines)


def test_from_day1_rewrites_the_file_without_touching_the_db(tmp_path, monkeypatch, capsys):
    src, out = tmp_path / "c.jsonl", tmp_path / "pool.txt"
    _write_jsonl(src, [{"results": [{"url": "https://www.g2.com/a"}, {"url": "https://zapier.com/b"}]}])

    def boom(*a, **k):
        raise AssertionError("must not open the store")

    monkeypatch.setattr(seed_mod.Store, "open", boom)
    assert seed_mod.main(["--from-day1", str(src), "--file", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == "g2.com\nzapier.com\n"
    assert capsys.readouterr().out == f"Wrote 2 domains to {out}\n"  # la línea entera: la ruta temporal trae dígitos


@pytest.mark.db
async def test_seed_fills_the_pool(store, tmp_path):
    f = tmp_path / "pool.txt"
    f.write_text("g2.com\nwww.capterra.com\n\n  zapier.com \ng2.com\n", encoding="utf-8")
    assert await seed(store, f) == 3
    assert await store.pool() == ["capterra.com", "g2.com", "zapier.com"]


# --- probe_path_blocking ---

def _res(*urls):
    return [{"search": 0, "pos": i, "url": u, "domain": registrable_domain(u), "title": None}
            for i, u in enumerate(urls)]


def _rr(*urls, cost=0.01):
    return RunResult(text="t", results=_res(*urls), cited=[], usage=Usage(1, 1, 1), cost_usd=cost,
                     stop_reason="end_turn")


class FakeEngine:
    """B0: cada corrida devuelve `b0(i)`; PB: `pb(i, req)`. Una excepción se levanta tal cual."""

    def __init__(self, b0, pb):
        self.b0, self.pb, self.requests = b0, pb, []

    async def run(self, req: RunRequest):
        self.requests.append(req)
        out = (self.b0 if req.arm_code == "B0" else self.pb)(req.idx)
        if isinstance(out, Exception):
            raise out
        return out


B0_URLS = ["https://www.g2.com/categories/crm", "https://g2.com/categories/email", "https://g2.com/products/x",
           "https://zapier.com/p/1", "https://hubspot.com/"]


async def test_probe_clean_case():
    engine = FakeEngine(lambda i: _rr(*B0_URLS), lambda i: _rr("https://g2.com/products/x", "https://capterra.com/p/1"))
    out = await run_probe(engine, Q1, n=4)
    entries = tuple(block_entries(Source("g2.com", "categories")))
    pb = [r for r in engine.requests if r.arm_code == "PB"]
    assert len(pb) == 4 and all(r.blocked == entries and r.query == Q1 for r in pb)
    assert sorted(r.idx for r in pb) == [0, 1, 2, 3]
    assert len([r for r in engine.requests if r.arm_code == "B0"]) == 4
    assert out == {
        "query": Q1, "entry": "g2.com/categories", "domain": "g2.com", "prefix": "categories", "n_per_arm": 4,
        "failed": 0, "errors": [], "leak_rate": 0.0, "same_domain_other_paths_seen": True, "works": True,
        "cost_usd": pytest.approx(0.08)}


async def test_probe_leak_case():
    def pb(i):  # fuga en 1 de 4 corridas
        return _rr("https://g2.com/categories/crm", "https://g2.com/products/x") if i == 0 else _rr("https://g2.com/products/x")

    out = await run_probe(FakeEngine(lambda i: _rr(*B0_URLS), pb), Q1, n=4)
    assert out["leak_rate"] == 0.25 and out["same_domain_other_paths_seen"] is True and out["works"] is False


async def test_probe_no_other_paths_means_it_does_not_work():
    out = await run_probe(FakeEngine(lambda i: _rr(*B0_URLS), lambda i: _rr("https://capterra.com/p/1")), Q1, n=3)
    assert out["leak_rate"] == 0.0 and out["same_domain_other_paths_seen"] is False and out["works"] is False


async def test_probe_domain_choice_counts_once_per_run_and_breaks_ties_alphabetically():
    # g2.com aparece 3 veces en una sola corrida; a.com y b.com en 2 corridas cada una -> gana a.com (alfabético).
    def b0(i):
        if i == 0:
            return _rr("https://g2.com/x/1", "https://g2.com/x/2", "https://g2.com/x/3", "https://a.com/docs/1")
        if i == 1:
            return _rr("https://b.com/blog/1", "https://a.com/docs/2")
        return _rr("https://b.com/blog/2")

    engine = FakeEngine(b0, lambda i: _rr("https://a.com/other"))
    out = await run_probe(engine, Q1, n=3)
    assert out["domain"] == "a.com" and out["prefix"] == "docs"
    assert out["entry"] == "a.com/docs"


async def test_probe_prefix_uses_host_without_www_and_breaks_ties_alphabetically():
    b0 = lambda i: _rr("https://www.g2.com/zeta/1", "https://g2.com/alpha/1", "https://g2.com/", "https://g2.com")  # noqa: E731
    out = await run_probe(FakeEngine(b0, lambda i: _rr("https://g2.com/zeta/2")), Q1, n=2)
    assert out["prefix"] == "alpha" and out["entry"] == "g2.com/alpha"


async def test_probe_skips_domains_without_paths():
    b0 = lambda i: _rr("https://g2.com/", "https://g2.com", "https://g2.com/", "https://zapier.com/apps/crm")  # noqa: E731
    out = await run_probe(FakeEngine(b0, lambda i: _rr("https://g2.com/")), Q1, n=2)
    assert out["domain"] == "zapier.com" and out["entry"] == "zapier.com/apps"


async def test_probe_raises_when_no_domain_has_a_path():
    with pytest.raises(RuntimeError, match="path"):
        await run_probe(FakeEngine(lambda i: _rr("https://g2.com/", "https://capterra.com"), lambda i: _rr()), Q1, n=2)


async def test_probe_counts_failed_runs_and_uses_successful_ones_only():
    def b0(i):
        return RuntimeError("boom") if i == 1 else _rr(*B0_URLS)

    def pb(i):
        if i < 2:
            return RuntimeError("boom")
        return _rr("https://g2.com/categories/crm", "https://g2.com/products/x") if i == 2 else _rr("https://g2.com/products/x")

    out = await run_probe(FakeEngine(b0, pb), Q1, n=4)
    assert out["failed"] == 3  # 1 de B0 y 2 de PB
    assert out["errors"] == [{"arm": "B0", "idx": 1, "error": "RuntimeError: boom"},
                             {"arm": "PB", "idx": 0, "error": "RuntimeError: boom"},
                             {"arm": "PB", "idx": 1, "error": "RuntimeError: boom"}]
    assert out["leak_rate"] == 0.5  # 1 de las 2 corridas bloqueadas buenas


async def test_probe_every_blocked_run_failing_still_reports_errors_and_never_works():
    def pb(i):
        return ValueError(f"400 invalid blocked_domains {i}")

    out = await run_probe(FakeEngine(lambda i: _rr(*B0_URLS), pb), Q1, n=3)
    assert out["works"] is False and out["leak_rate"] is None and out["failed"] == 3
    assert out["errors"][0] == {"arm": "PB", "idx": 0, "error": "ValueError: 400 invalid blocked_domains 0"}
    assert out["cost_usd"] == pytest.approx(0.03)


async def test_probe_does_not_count_failed_partial_cost_as_ok():
    err = RuntimeError("late")
    err.partial_cost_usd = 0.5
    out = await run_probe(FakeEngine(lambda i: _rr(*B0_URLS), lambda i: err if i == 0 else _rr("https://g2.com/products/x")),
                          Q1, n=2)
    assert out["cost_usd"] == pytest.approx(0.02 + 0.01 + 0.5)


def test_probe_main_all_blocked_failures_writes_json_and_exits_1(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(probe_mod, "get_settings", lambda: Settings(_env_file=None, engine_mode="replay"))
    monkeypatch.setattr(probe_mod, "make_engine",
                        lambda s: FakeEngine(lambda i: _rr(*B0_URLS), lambda i: RuntimeError("429 rate limited")))
    out = tmp_path / "p.json"
    assert probe_mod.main(["--yes-spend", "--n", "2", "--out", str(out)]) == 1
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["works"] is False and data["leak_rate"] is None
    assert [e["error"] for e in data["errors"]] == ["RuntimeError: 429 rate limited"] * 2
    assert "429 rate limited" in capsys.readouterr().out


async def test_probe_raises_when_every_b0_run_fails():
    with pytest.raises(RuntimeError, match="B0.*x"):
        await run_probe(FakeEngine(lambda i: RuntimeError("x"), lambda i: _rr()), Q1, n=3)


async def test_probe_limits_concurrency_to_five():
    live = peak = 0

    class Slow:
        async def run(self, req):
            nonlocal live, peak
            live += 1
            peak = max(peak, live)
            await asyncio.sleep(0.01)
            live -= 1
            return _rr(*B0_URLS)

    await run_probe(Slow(), Q1, n=12)
    assert 1 < peak <= 5


def test_probe_main_without_yes_spend_prints_the_plan(monkeypatch, capsys, tmp_path):
    def boom(*a, **k):
        raise AssertionError("no engine and no settings without --yes-spend")

    monkeypatch.setattr(probe_mod, "make_engine", boom)
    monkeypatch.setattr(probe_mod, "get_settings", boom)
    assert probe_mod.main(["--out", str(tmp_path / "p.json")]) == 0
    out = capsys.readouterr().out
    assert "20 runs" in out and f"{20 * COST_RUN_SEARCH:.2f}" in out and "--yes-spend" in out
    assert Q1 in out
    assert not (tmp_path / "p.json").exists()


def test_probe_main_with_yes_spend_writes_json(monkeypatch, capsys, tmp_path):
    settings = Settings(_env_file=None, engine_mode="replay")
    seen = {}

    def fake_make(s):
        seen["mode"] = s.engine_mode
        return FakeEngine(lambda i: _rr(*B0_URLS), lambda i: _rr("https://g2.com/products/x"))

    monkeypatch.setattr(probe_mod, "get_settings", lambda: settings)
    monkeypatch.setattr(probe_mod, "make_engine", fake_make)
    out = tmp_path / "sub" / "dir" / "p.json"
    assert probe_mod.main(["--yes-spend", "--n", "3", "--out", str(out)]) == 0
    assert seen["mode"] == "live"
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["works"] is True and data["n_per_arm"] == 3 and data["entry"] == "g2.com/categories"
    assert "works" in capsys.readouterr().out.lower()


# --- launch ---

class FakeQueue:
    def __init__(self):
        self.calls = []

    async def enqueue_job(self, *args, **kwargs):
        self.calls.append((args, kwargs))


def _inputs(settings, **over):
    args = dict(query="best crm for agencies?", brand="monday", aliases_text="monday.com", competitors_text="HubSpot",
                sources_text="g2.com", settings=settings)
    args.update(over)
    return validate_experiment_inputs(**args)


@pytest.mark.db
async def test_launch_creates_and_enqueues(store, tmp_path):
    settings = Settings(_env_file=None, engine_mode="replay", engine_model="mdl", search_tool_version="tv",
                        replay_path=str(tmp_path / "demo.jsonl"))  # sin demo.json: los brazos los calcula el pipeline
    inputs = _inputs(settings)
    queue = FakeQueue()
    exp_id, url, recorded = await launch(store=store, queue=queue, settings=settings, inputs=inputs,
                                         base_url="http://x:8000")
    e = await store.get_experiment(exp_id)
    assert url == f"http://x:8000/r/{e['public_token']}"
    assert (e["query"], e["brand"], e["brand_aliases"], e["competitors"], e["sources"]) == (
        "best crm for agencies?", "monday", ["monday.com"], ["HubSpot"], ["g2.com"])
    assert (e["engine_mode"], e["model"], e["tool_version"], e["status"]) == ("replay", "mdl", "tv", "queued")
    assert e["est_cost_usd"] == pytest.approx(inputs.est_cost_usd, abs=1e-4)
    assert queue.calls == [(("experiment_job", exp_id), {"_job_id": f"exp-{exp_id}"})]
    assert recorded is False and await store.arm_specs(exp_id) == []


class ArmsAtEnqueue(FakeQueue):
    """Anota qué brazos tenía el experimento en el momento de encolarlo."""

    def __init__(self, store):
        super().__init__()
        self.store, self.arms = store, None

    async def enqueue_job(self, *args, **kwargs):
        self.arms = [a.code for a in await self.store.arm_specs(args[1])]
        await super().enqueue_job(*args, **kwargs)


@pytest.mark.db
async def test_launch_applies_the_recorded_arms_before_enqueueing(store, tmp_path):
    arms = [{"code": "B0", "kind": "baseline", "blocked": [], "target": None, "dose": 0, "search": True, "n": 2},
            {"code": "PL:p3.com", "kind": "placebo", "blocked": ["p3.com", "www.p3.com"], "target": "p3.com",
             "dose": None, "search": True, "n": 2}]
    (tmp_path / "demo.json").write_text(json.dumps(
        {"query": "best crm for agencies?", "brand": "monday", "brand_aliases": ["monday.com"],
         "competitors": ["HubSpot"], "sources": ["g2.com"], "arms": arms, "notes": ["nota"]}), encoding="utf-8")
    settings = Settings(_env_file=None, engine_mode="replay", replay_path=str(tmp_path / "demo.jsonl"))
    queue = ArmsAtEnqueue(store)
    exp_id, _, recorded = await launch(store=store, queue=queue, settings=settings, inputs=_inputs(settings),
                                       base_url="http://x:8000")
    assert recorded is True and queue.arms == ["B0", "PL:p3.com"]
    assert (await store.get_experiment(exp_id))["notes"] == ["nota"]


def _no_services(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("nothing may be opened")

    monkeypatch.setattr(launch_mod.Store, "open", boom)
    monkeypatch.setattr(launch_mod, "create_pool", boom)


def test_launch_main_live_without_yes_spend_stops(monkeypatch, capsys):
    monkeypatch.setattr(launch_mod, "get_settings", lambda: Settings(_env_file=None, engine_mode="live"))
    _no_services(monkeypatch)
    assert launch_mod.main(["--query", "best crm for agencies?", "--brand", "monday", "--source", "g2.com"]) == 1
    out = capsys.readouterr().out
    assert "--yes-spend" in out and "USD" in out


def test_launch_main_invalid_source_returns_1(monkeypatch, capsys):
    monkeypatch.setattr(launch_mod, "get_settings", lambda: Settings(_env_file=None, engine_mode="replay"))
    _no_services(monkeypatch)
    assert launch_mod.main(["--query", "best crm for agencies?", "--brand", "monday", "--source", "not a domain"]) == 1
    assert "Invalid source" in capsys.readouterr().out


@pytest.mark.parametrize("mode, recorded, line", [
    ("replay", True, "Using the arms recorded in data/replay/demo.json."),
    ("replay", False, "Not using recorded arms: data/replay/demo.json is missing, has no arms, or has another "
                      "question or sources."),
    ("live", False, None),
])
def test_launch_main_opens_store_and_queue(monkeypatch, capsys, mode, recorded, line):
    settings = Settings(_env_file=None, engine_mode=mode)
    calls = []

    class FStore:
        async def apply_schema(self): calls.append("schema")
        async def close(self): calls.append("store-closed")

    class FPool(FakeQueue):
        async def aclose(self): calls.append("pool-closed")

    pool = FPool()

    async def fake_open(dsn):
        calls.append(("open", dsn))
        return FStore()

    async def fake_create_pool(rs):
        calls.append("create_pool")
        return pool

    async def fake_launch(*, store, queue, settings, inputs, base_url):
        calls.append(("launch", inputs.brand, inputs.competitors, inputs.sources, inputs.brand_aliases, base_url))
        return 7, f"{base_url}/r/tok", recorded

    monkeypatch.setattr(launch_mod, "get_settings", lambda: settings)
    monkeypatch.setattr(launch_mod.Store, "open", fake_open)
    monkeypatch.setattr(launch_mod, "create_pool", fake_create_pool)
    monkeypatch.setattr(launch_mod, "launch", fake_launch)
    argv = ["--query", "best crm for agencies?", "--brand", "monday", "--aliases", "monday.com, Monday CRM",
            "--competitor", "HubSpot", "--competitor", "Salesforce", "--source", "g2.com", "--source", "capterra.com"]
    assert launch_mod.main(argv + (["--yes-spend"] if mode == "live" else [])) == 0
    assert calls == [("open", settings.database_url), "schema", "create_pool",
                     ("launch", "monday", ["HubSpot", "Salesforce"], ["g2.com", "capterra.com"],
                      ["monday.com", "Monday CRM"], "http://localhost:8000"),
                     "pool-closed", "store-closed"]
    out = capsys.readouterr().out
    assert "Experiment 7 queued" in out and "http://localhost:8000/r/tok" in out and f"Mode: {mode}" in out
    if line:
        assert line in out.splitlines()
    else:  # en vivo los brazos grabados nunca se usan: ni se mencionan
        assert "recorded arms" not in out.lower()


# --- volcado e importación ---

async def _done_experiment(store, *, public=True):
    eid, tok = await store.create_experiment(
        query="best crm?", brand="monday", brand_aliases=["monday.com"], competitors=["HubSpot"],
        sources=["g2.com"], engine_mode="live", model="m", tool_version="t", est_cost_usd=9.417)
    await store.add_notes(eid, ["nota uno"])
    await store.save_report(eid, {"verdict": "ok", "effects": [{"source": "g2.com", "delta": 0.25}]})
    await store.set_public(eid, public)
    await store.set_status(eid, "done")
    return eid, tok


@pytest.mark.db
async def test_dump_and_import_roundtrip(store):
    eid, tok = await _done_experiment(store)
    dump = await store.dump_experiment(eid)
    assert set(dump) == {"public_token", "query", "brand", "brand_aliases", "competitors", "sources", "notes",
                         "engine_mode", "model", "tool_version", "est_cost_usd", "report", "is_public",
                         "created_at", "finished_at"}
    assert dump["est_cost_usd"] == pytest.approx(9.417) and isinstance(dump["created_at"], str)
    assert isinstance(dump["finished_at"], str)
    json.dumps(dump)  # serializable

    before = await store.get_experiment(eid)
    await store._execute("DELETE FROM experiment WHERE id = %s", (eid,))
    assert await store.get_experiment_by_token(tok) is None

    assert await store.import_experiment(dump) is True
    e = await store.get_experiment_by_token(tok)
    assert e["status"] == "done" and e["is_public"] is True and e["report"] == before["report"]
    assert e["notes"] == ["nota uno"] and e["engine_mode"] == "live" and e["est_cost_usd"] == pytest.approx(9.417)
    assert e["created_at"] == before["created_at"] and e["finished_at"] == before["finished_at"]
    assert await store.import_experiment(dump) is False
    assert len(await store.list_experiments()) == 1


@pytest.mark.db
async def test_dump_rejects_unfinished_or_missing(store, exp):
    with pytest.raises(ValueError, match="not done"):
        await store.dump_experiment(exp)
    with pytest.raises(ValueError, match="not found"):
        await store.dump_experiment(9999)
    await store.set_status(exp, "done")  # done pero sin reporte
    with pytest.raises(ValueError, match="report"):
        await store.dump_experiment(exp)


@pytest.mark.db
async def test_import_names_the_missing_key(store):
    eid, _ = await _done_experiment(store)
    dump = await store.dump_experiment(eid)
    del dump["report"]
    with pytest.raises(ValueError, match="report"):
        await store.import_experiment(dump)


@pytest.mark.db
async def test_import_reports_main_on_a_json_array(store, tmp_path, monkeypatch, capsys):
    e1, t1 = await _done_experiment(store)
    e2, t2 = await _done_experiment(store, public=False)
    dumps = [await store.dump_experiment(e1), await store.dump_experiment(e2)]
    await store._execute("DELETE FROM experiment WHERE id = %s", (e1,))  # e2 sigue presente
    f = tmp_path / "reports.json"
    f.write_text(json.dumps(dumps), encoding="utf-8")
    monkeypatch.setattr(import_reports, "get_settings", lambda: Settings(_env_file=None, database_url=TEST_DSN))

    assert await asyncio.to_thread(import_reports.main, [str(f)]) == 0
    assert "Imported 1 of 2 (1 already present)" in capsys.readouterr().out
    assert (await store.get_experiment_by_token(t1))["is_public"] is True
    assert (await store.get_experiment_by_token(t2))["is_public"] is False


@pytest.mark.db
async def test_import_reports_validates_everything_before_inserting(store, tmp_path, monkeypatch, capsys):
    eid, tok = await _done_experiment(store)
    good = await store.dump_experiment(eid)
    await store._execute("DELETE FROM experiment WHERE id = %s", (eid,))
    bad = dict(good, public_token="otro")
    del bad["query"]
    f = tmp_path / "reports.json"
    f.write_text(json.dumps([good, bad]), encoding="utf-8")
    monkeypatch.setattr(import_reports, "get_settings", lambda: Settings(_env_file=None, database_url=TEST_DSN))

    assert await asyncio.to_thread(import_reports.main, [str(f)]) == 1
    assert "query" in capsys.readouterr().out
    assert await store.get_experiment_by_token(tok) is None  # el bueno tampoco se insertó


def test_import_reports_rejects_a_non_array(tmp_path, capsys):
    f = tmp_path / "r.json"
    f.write_text("{}", encoding="utf-8")
    assert import_reports.main([str(f)]) == 1
    assert "array" in capsys.readouterr().out
