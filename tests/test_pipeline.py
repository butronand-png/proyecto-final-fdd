import asyncio

import pytest
from app.config import Settings
from app.engine import ReplayMiss, RunResult
from app.extract import BrandLabel
from app.limiter import NoopLimiter
from app.pipeline import run_experiment
from app.pricing import Usage
pytestmark = pytest.mark.db

class ScriptedEngine:
    """Devuelve marcas ya extraídas: no hace falta extractor."""
    def __init__(self, brands_for, fail_codes=()):
        self.brands_for, self.fail_codes, self.calls = brands_for, set(fail_codes), []
    async def run(self, req):
        self.calls.append((req.arm_code, req.idx))
        if req.arm_code in self.fail_codes:
            raise RuntimeError("boom")
        doms = ["g2.com", "reddit.com", "capterra.com"] if req.arm_code == "B0" else []
        return RunResult(text="t", results=[{"url": f"https://{d}/", "domain": d, "search": 0, "pos": 0, "title": ""} for d in doms],
                         cited=[], usage=Usage(1000, 100, int(req.search)), cost_usd=0.01 if req.search else 0.0005,
                         stop_reason="end_turn",
                         brands=[{"brand": b, "raw": b, "label": "recommended", "rank": i + 1}
                                 for i, b in enumerate(self.brands_for(req.arm_code, req.idx))])

class NeverExtractor:
    async def extract(self, q, t): raise AssertionError("no debe llamarse")

def S(**kw):
    base = dict(n_b0=10, n_sb=4, n_arm=5, max_concurrency=4, max_daily_usd=100.0, max_experiment_usd=100.0)
    return Settings(_env_file=None, **{**base, **kw})

async def _new(store, brand="monday", sources=("g2.com",)):
    eid, _ = await store.create_experiment(query="q", brand=brand, brand_aliases=[], competitors=[],
        sources=list(sources), engine_mode="replay", model="m", tool_version="t", est_cost_usd=1)
    await store.add_to_pool([f"p{i}.com" for i in range(20)])
    return eid

def _brands(code, i):
    return [] if code == "SRC:g2.com" else ["hubspot", "monday"]

async def test_full_experiment_and_resume_is_idempotent(store):
    eid = await _new(store); eng = ScriptedEngine(_brands)
    kw = dict(store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    assert await run_experiment(eid, **kw) == "done"
    report = (await store.get_experiment(eid))["report"]
    assert {s["source"]: s for s in report["sources"]}["g2.com"]["diff"] == pytest.approx(-1.0)
    n = len(eng.calls)
    assert n == len(set(eng.calls)) == (await store.progress(eid))["ok"]
    assert await run_experiment(eid, **kw) == "done" and len(eng.calls) == n

async def test_budget_pause_then_resume_without_duplicates(store):
    eid = await _new(store); eng = ScriptedEngine(_brands)
    kw = dict(store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter())
    assert await run_experiment(eid, settings=S(max_experiment_usd=0.05), **kw) == "paused_budget"
    p = await store.progress(eid)
    assert p["ok"] < p["planned"]
    assert await run_experiment(eid, settings=S(), **kw) == "done"
    assert len(eng.calls) == len(set(eng.calls))

async def test_study_mode_picks_leader(store):
    eid = await _new(store, brand=None, sources=())
    eng = ScriptedEngine(lambda c, i: ["hubspot"] + (["monday"] if i % 2 else []))
    await run_experiment(eid, store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    e = await store.get_experiment(eid)
    assert e["brand"] == "hubspot" and e["report"]["mode"] == "study"

async def test_too_many_failures_mark_error(store):
    eid = await _new(store, sources=("g2.com", "reddit.com", "capterra.com"))
    eng = ScriptedEngine(_brands, fail_codes={"SRC:g2.com", "SRC:reddit.com", "SRC:capterra.com"})
    status = await run_experiment(eid, store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    e = await store.get_experiment(eid)
    assert status == "error" and "failed runs" in e["error"]


# --- Pruebas adicionales: reserva de gasto, intervenciones calculadas una vez, costos y fallas ---

class YieldingEngine(ScriptedEngine):
    """Cede el control en cada corrida, como una llamada de red: las corridas se solapan."""
    async def run(self, req):
        await asyncio.sleep(0)
        return await super().run(req)

class PartialCostError(RuntimeError):
    partial_cost_usd = 0.003

class FailingEngine(ScriptedEngine):
    def __init__(self, brands_for, exc, fail_code="SB"):
        super().__init__(brands_for)
        self.exc, self.fail_code = exc, fail_code
    async def run(self, req):
        if req.arm_code == self.fail_code:
            self.calls.append((req.arm_code, req.idx))
            raise self.exc
        return await super().run(req)

class NoBrandsEngine(ScriptedEngine):
    """Como el motor en vivo: no trae marcas, hay que extraerlas."""
    async def run(self, req):
        r = await super().run(req)
        r.brands = None
        return r

class FakeExtractor:
    def __init__(self): self.calls = 0
    async def extract(self, q, t):
        self.calls += 1
        return [BrandLabel("monday", "Monday", "recommended", 1)], 0.002

class BrokenExtractor:
    async def extract(self, q, t): raise RuntimeError("bad json")

def _kw(store, eng, extractor=None):
    return dict(store=store, engine=eng, extractor=extractor or NeverExtractor(), limiter=NoopLimiter())

async def test_reservation_keeps_concurrent_runs_under_the_cap(store):
    eid = await _new(store)
    eng = YieldingEngine(_brands)
    status = await run_experiment(eid, settings=S(max_concurrency=12, max_experiment_usd=0.05), **_kw(store, eng))
    assert status == "paused_budget"
    assert await store.spent_experiment(eid) <= 0.05
    assert 0 < len(eng.calls) < 12

async def test_daily_cap_pauses_too(store):
    eid = await _new(store)
    eng = YieldingEngine(_brands)
    status = await run_experiment(eid, settings=S(max_concurrency=12, max_daily_usd=0.05), **_kw(store, eng))
    assert status == "paused_budget" and await store.spent_experiment(eid) <= 0.05
    assert (await store.get_experiment(eid))["report"] is None

async def test_intervention_arms_are_computed_once(store):
    eid = await _new(store)
    eng = ScriptedEngine(_brands)
    # Con 1 corrida a la vez, 0.14 alcanza para la línea base (0.102) y solo 3 corridas de intervención.
    assert await run_experiment(eid, settings=S(max_concurrency=1, max_experiment_usd=0.14), **_kw(store, eng)) == "paused_budget"
    before = {r["code"] for r in await store.runs(eid)}
    assert any(c.startswith("SRC:") for c in before)
    planned_before = (await store.progress(eid))["planned"]
    # El pool crece entre llamadas: recalcular cambiaría los placebos.
    await store.add_to_pool([f"aaa{i}.com" for i in range(30)])
    assert await run_experiment(eid, settings=S(max_concurrency=1), **_kw(store, eng)) == "done"
    assert {r["code"] for r in await store.runs(eid)} == before
    assert (await store.progress(eid))["planned"] == planned_before
    assert len(eng.calls) == len(set(eng.calls))

async def test_engine_partial_cost_is_recorded(store):
    eid = await _new(store)
    eng = FailingEngine(_brands, PartialCostError("cut"))
    status = await run_experiment(eid, settings=S(), **_kw(store, eng))
    assert status == "error"
    assert await store.spent_experiment(eid) == pytest.approx(10 * 0.01 + 4 * 0.003)
    sb = [r for r in await store.runs(eid) if r["code"] == "SB"]
    assert all(r["status"] == "error" and r["error"] == "PartialCostError: cut" for r in sb)

async def test_replay_miss_stores_its_own_message(store):
    eid = await _new(store)
    eng = FailingEngine(_brands, ReplayMiss("no recorded run for arm"))
    assert await run_experiment(eid, settings=S(), **_kw(store, eng)) == "error"
    sb = [r for r in await store.runs(eid) if r["code"] == "SB"]
    assert {r["error"] for r in sb} == {"not in replay recording"}

async def test_extraction_path_stores_dict_brands_and_cost(store):
    eid = await _new(store)
    ext = FakeExtractor()
    eng = NoBrandsEngine(_brands)
    assert await run_experiment(eid, settings=S(n_b0=2, n_sb=1, n_arm=2), **_kw(store, eng, ext)) == "done"
    assert ext.calls == len(eng.calls) > 0
    b0 = [r for r in await store.runs(eid) if r["code"] == "B0"]
    assert b0[0]["brands"] == [{"brand": "monday", "raw": "Monday", "label": "recommended", "rank": 1}]
    assert b0[0]["cost_usd"] == pytest.approx(0.01 + 0.002)

async def test_extraction_failure_keeps_engine_cost(store):
    eid = await _new(store)
    eng = NoBrandsEngine(_brands)
    status = await run_experiment(eid, settings=S(n_b0=2, n_sb=1), **_kw(store, eng, BrokenExtractor()))
    assert status == "error"
    runs = await store.runs(eid)
    assert all(r["status"] == "error" and r["error"] == "RuntimeError: bad json" for r in runs)
    assert await store.spent_experiment(eid) == pytest.approx(2 * 0.01 + 0.0005)

async def test_study_mode_without_brands_ends_in_error(store):
    eid = await _new(store, brand=None, sources=())
    eng = ScriptedEngine(lambda c, i: [])
    assert await run_experiment(eid, settings=S(), **_kw(store, eng)) == "error"
    e = await store.get_experiment(eid)
    assert e["status"] == "error" and e["error"] == "no brands recommended in baseline"
    assert e["report"] is None and e["brand"] is None
    assert all(r["kind"] in ("baseline", "no_search") for r in await store.runs(eid))
