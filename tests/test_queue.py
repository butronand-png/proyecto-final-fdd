"""La cola de experimentos (`app.queue`): crear, aplicar los brazos grabados y encolar en un solo lugar."""
from __future__ import annotations

import json

import pytest

from app.config import Settings
from app.inputs import validate_experiment_inputs
from app.queue import ArqQueue, MemoryQueue, create_and_enqueue

Q = "What's the best CRM for a small marketing agency?"
ARMS = [{"code": "B0", "kind": "baseline", "blocked": [], "target": None, "dose": 0, "search": True, "n": 2},
        {"code": "PL:p3.com", "kind": "placebo", "blocked": ["p3.com", "www.p3.com"], "target": "p3.com",
         "dose": None, "search": True, "n": 2}]


class ArmsAtEnqueue(MemoryQueue):
    """Anota qué brazos tenía el experimento en el momento de encolarlo."""

    def __init__(self, store):
        super().__init__()
        self.store, self.arms = store, None

    async def enqueue_experiment(self, exp_id: int) -> None:
        self.arms = [a.code for a in await self.store.arm_specs(exp_id)]
        await super().enqueue_experiment(exp_id)


def _settings(tmp_path, mode: str) -> Settings:
    """Con un demo.json que trae brazos para la misma pregunta y fuentes que `_inputs`."""
    (tmp_path / "demo.json").write_text(
        json.dumps({"query": Q, "sources": ["g2.com"], "arms": ARMS, "notes": ["recorded note"]}), encoding="utf-8")
    return Settings(_env_file=None, engine_mode=mode, engine_model="mdl", search_tool_version="tv",
                    replay_path=str(tmp_path / "demo.jsonl"))


def _inputs(settings: Settings):
    return validate_experiment_inputs(query=Q, brand="Monday", aliases_text="monday.com", competitors_text="HubSpot",
                                      sources_text="g2.com", settings=settings)


@pytest.mark.db
async def test_create_and_enqueue_creates_the_recorded_arms_before_the_queue_gets_the_id(store, tmp_path):
    settings = _settings(tmp_path, "replay")
    inputs = _inputs(settings)
    queue = ArmsAtEnqueue(store)
    exp_id, token, recorded = await create_and_enqueue(store, queue, settings, inputs)
    assert recorded is True and queue.ids == [exp_id] and queue.arms == ["B0", "PL:p3.com"]
    e = await store.get_experiment(exp_id)
    assert e["public_token"] == token and e["notes"] == ["recorded note"]
    assert (e["query"], e["brand"], e["brand_aliases"], e["competitors"], e["sources"]) == (
        Q, "Monday", ["monday.com"], ["HubSpot"], ["g2.com"])
    # El modo, el modelo y la versión de la herramienta salen de la configuración del servidor.
    assert (e["engine_mode"], e["model"], e["tool_version"], e["status"]) == ("replay", "mdl", "tv", "queued")
    assert e["est_cost_usd"] == pytest.approx(inputs.est_cost_usd, abs=1e-4)
    assert e["public_study"] is False  # el admin y launch nunca crean experimentos del estudio (R90)


@pytest.mark.db
async def test_create_and_enqueue_in_live_mode_applies_no_recorded_arms(store, tmp_path):
    settings = _settings(tmp_path, "live")  # el mismo demo.json: en vivo nunca se usa
    queue = ArmsAtEnqueue(store)
    exp_id, _, recorded = await create_and_enqueue(store, queue, settings, _inputs(settings))
    assert recorded is False and queue.ids == [exp_id] and queue.arms == []
    e = await store.get_experiment(exp_id)
    assert (e["engine_mode"], e["notes"]) == ("live", [])


async def test_arq_queue_enqueues_the_worker_job_with_its_id():
    class Pool:
        def __init__(self):
            self.calls = []

        async def enqueue_job(self, *args, **kwargs):
            self.calls.append((args, kwargs))

    pool = Pool()
    await ArqQueue(pool).enqueue_experiment(7)
    assert pool.calls == [(("experiment_job", 7), {"_job_id": "exp-7"})]
