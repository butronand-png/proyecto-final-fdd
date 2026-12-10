"""La demo grabada congela sus brazos: la repetición no los recalcula con la pila de dominios de hoy."""
import json
from pathlib import Path

import pytest

from app.arms import ArmSpec
from app.config import Settings
from app.demo import apply_recorded_arms, demo_path, load_demo
from app.engine import ReplayEngine
from app.limiter import NoopLimiter
from app.pipeline import run_experiment
from scripts.export_replay import export_replay
from tests.test_pipeline import NeverExtractor, S, ScriptedEngine, _brands

Q = "best crm?"  # la pregunta del fixture `exp`, que tiene la fuente g2.com
ARMS = [
    {"code": "B0", "kind": "baseline", "blocked": [], "target": None, "dose": 0, "search": True, "n": 2},
    {"code": "SB", "kind": "no_search", "blocked": [], "target": None, "dose": None, "search": False, "n": 1},
    {"code": "SRC:g2.com", "kind": "source", "blocked": ["g2.com", "www.g2.com"], "target": "g2.com", "dose": None,
     "search": True, "n": 2},
    {"code": "PL:p3.com", "kind": "placebo", "blocked": ["p3.com", "www.p3.com"], "target": "p3.com", "dose": None,
     "search": True, "n": 2},
]
NOTES = ["D4 skipped: only 3 domains retrieved in baseline"]


def _settings(tmp_path, mode="replay"):
    return Settings(_env_file=None, engine_mode=mode, replay_path=str(tmp_path / "demo.jsonl"))


def _write_demo(tmp_path, **over):
    demo = {"query": Q, "brand": "monday", "brand_aliases": ["monday.com"], "competitors": ["HubSpot"],
            "sources": ["g2.com"], "arms": ARMS, "notes": NOTES}
    demo.update(over)
    (tmp_path / "demo.json").write_text(json.dumps(demo), encoding="utf-8")


def test_demo_path_is_demo_json_next_to_the_replay_file(tmp_path):
    assert demo_path(_settings(tmp_path)) == tmp_path / "demo.json"
    assert demo_path(Settings(_env_file=None)) == Path("data/replay/demo.json")


def test_load_demo(tmp_path):
    settings, f = _settings(tmp_path), tmp_path / "demo.json"
    assert load_demo(settings) is None  # no existe
    f.write_text("{not json", encoding="utf-8")
    assert load_demo(settings) is None
    f.write_text("[1, 2]", encoding="utf-8")
    assert load_demo(settings) is None  # JSON válido pero no es un objeto
    f.write_text('{"query": "q", "sources": []}', encoding="utf-8")
    assert load_demo(settings) == {"query": "q", "sources": []}


@pytest.mark.db
async def test_apply_recorded_arms_creates_the_recorded_arms_and_notes(store, exp, tmp_path):
    _write_demo(tmp_path)
    assert await apply_recorded_arms(store, exp, query=Q, sources=["g2.com"], settings=_settings(tmp_path)) is True
    assert await store.arm_specs(exp) == [
        ArmSpec(a["code"], a["kind"], tuple(a["blocked"]), a["target"], a["dose"], a["search"], a["n"]) for a in ARMS]
    assert (await store.progress(exp))["planned"] == 7
    assert (await store.get_experiment(exp))["notes"] == NOTES


@pytest.mark.db
@pytest.mark.parametrize("case", ["live", "other_query", "other_sources", "old_demo_without_arms", "missing_file",
                                  "invalid_json", "malformed_arm"])
async def test_apply_recorded_arms_touches_nothing_otherwise(store, exp, tmp_path, case):
    settings, query, sources = _settings(tmp_path), Q, ["g2.com"]
    _write_demo(tmp_path)
    if case == "live":
        settings = _settings(tmp_path, mode="live")
    elif case == "other_query":
        query = "best crm for agencies?"
    elif case == "other_sources":
        sources = ["g2.com", "capterra.com"]
    elif case == "old_demo_without_arms":  # un demo.json de antes de R49: solo las entradas
        (tmp_path / "demo.json").write_text(json.dumps(
            {"query": Q, "brand": "monday", "brand_aliases": [], "competitors": [], "sources": ["g2.com"]}))
    elif case == "missing_file":
        (tmp_path / "demo.json").unlink()
    elif case == "invalid_json":
        (tmp_path / "demo.json").write_text("{", encoding="utf-8")
    else:  # un brazo mal formado: no se aplica ninguno (ni las notas)
        _write_demo(tmp_path, arms=[ARMS[0], {**ARMS[3], "n": "2"}])

    assert await apply_recorded_arms(store, exp, query=query, sources=sources, settings=settings) is False
    assert await store.arm_specs(exp) == []
    assert (await store.get_experiment(exp))["notes"] == []


async def _new_experiment(store) -> int:
    eid, _ = await store.create_experiment(
        query=Q, brand="monday", brand_aliases=[], competitors=[], sources=["g2.com"], engine_mode="replay",
        model="m", tool_version="t", est_cost_usd=1.0)
    return eid


@pytest.mark.db
async def test_replay_reuses_the_recorded_arms_after_the_domain_pool_grows(store, tmp_path):
    # 1. Grabación: un experimento con placebos (PL y P16) corrido con el motor falso y exportado.
    await store.add_to_pool([f"p{i}.com" for i in range(20)])
    rec = await _new_experiment(store)
    assert await run_experiment(rec, store=store, engine=ScriptedEngine(_brands), extractor=NeverExtractor(),
                                limiter=NoopLimiter(), settings=S()) == "done"
    out = tmp_path / "demo.jsonl"
    await export_replay(store, rec, out)
    recorded = await store.arm_specs(rec)
    assert {"placebo", "placebo_dose"} <= {a.kind for a in recorded}
    assert json.loads((tmp_path / "demo.json").read_text(encoding="utf-8"))["arms"][0]["code"] == "B0"

    # 2. La pila crece después de grabar (p. ej. el estudio corre en la misma base).
    await store.add_to_pool([f"study{i}.com" for i in range(40)])
    settings = S(engine_mode="replay", replay_path=str(out))
    deps = dict(store=store, engine=ReplayEngine.from_jsonl(out), extractor=NeverExtractor(), limiter=NoopLimiter(),
                settings=settings)

    # Sin los brazos grabados, los placebos salen de la pila nueva y no están en la grabación.
    plain = await _new_experiment(store)
    await run_experiment(plain, **deps)
    assert any(r["error"] == "not in replay recording" for r in await store.runs(plain))

    # 3. Con los brazos grabados: mismos códigos y listas de bloqueo, y ninguna corrida falla.
    eid = await _new_experiment(store)
    assert await apply_recorded_arms(store, eid, query=Q, sources=["g2.com"], settings=settings) is True
    assert await run_experiment(eid, **deps) == "done"
    assert [(a.code, a.blocked) for a in await store.arm_specs(eid)] == [(a.code, a.blocked) for a in recorded]
    runs = await store.runs(eid)
    assert len(runs) == (await store.progress(rec))["planned"]
    assert all(r["status"] == "ok" for r in runs)  # ninguna "not in replay recording"
    assert (await store.get_experiment(eid))["notes"] == (await store.get_experiment(rec))["notes"] != []
