import asyncio
from contextlib import asynccontextmanager
from types import SimpleNamespace

import psycopg
import pytest

import app.pipeline as pipeline
import app.worker as w
from app.limiter import NoopLimiter
from app.queue import EXPERIMENT_JOB, job_id
from app.store import CANCELLED
from tests.test_pipeline import NeverExtractor, S, ScriptedEngine, _brands, _new
from tests.test_web_admin import _app, _client, login


class LockStore:
    def __init__(self, free, exp=None):
        self.free = free
        self.exp = {"id": 7, "status": "queued", "engine_mode": "replay"} if exp is None else exp
        self.statuses = []
        self.released = False
    @asynccontextmanager
    async def try_lock(self, exp_id):
        try:
            yield self.free
        finally:
            self.released = True
    async def get_experiment(self, exp_id): return self.exp or None
    async def set_status(self, exp_id, status, *, phase=None, error=None):
        self.statuses.append((exp_id, status, phase, error))


def _ctx(store, mode="replay"):
    return {"settings": SimpleNamespace(engine_mode=mode), "engine": None, "extractor": None, "limiter": None,
            "store": store}


@pytest.fixture
def calls(monkeypatch):
    called = []
    async def fake_run(exp_id, **kw): called.append(exp_id); return "done"
    monkeypatch.setattr(w, "run_experiment", fake_run)
    return called


async def test_job_skips_when_locked(calls):
    assert await w.experiment_job(_ctx(LockStore(False)), 7) == "busy" and calls == []
    assert await w.experiment_job(_ctx(LockStore(True)), 7) == "done" and calls == [7]


async def test_job_missing_experiment(calls):
    store = LockStore(True, exp={})
    assert await w.experiment_job(_ctx(store), 7) == "missing"
    assert calls == [] and store.statuses == []


# run_experiment reanuda todo estado distinto de done (paused_budget y error incluidos): la guarda los cubre todos.
@pytest.mark.parametrize("status", ["queued", "running", "paused_budget", "error"])
async def test_job_refuses_a_mode_mismatch(calls, status):
    store = LockStore(True, exp={"id": 7, "status": status, "engine_mode": "replay"})
    assert await w.experiment_job(_ctx(store, mode="live"), 7) == "mode_mismatch"
    assert calls == []
    assert store.statuses == [(7, "error", None, "Engine mode mismatch: the experiment was created in replay mode "
                                                 "and this worker runs in live mode.")]


async def test_job_runs_when_modes_match(calls):
    store = LockStore(True, exp={"id": 7, "status": "running", "engine_mode": "live"})
    assert await w.experiment_job(_ctx(store, mode="live"), 7) == "done"
    assert calls == [7] and store.statuses == []


async def test_job_does_not_flag_a_finished_experiment_with_another_mode(calls):
    store = LockStore(True, exp={"id": 7, "status": "done", "engine_mode": "replay"})
    assert await w.experiment_job(_ctx(store, mode="live"), 7) == "done"
    assert calls == [7] and store.statuses == []  # run_experiment lo trata (devuelve sin repetir)


# `docker compose stop worker` corta el trabajo y arq lo deja en la cola para correrlo otra vez al arrancar.
# Si el admin lo canceló entre tanto (R51), el worker no lo reanuda ni cambia su mensaje (ni por otro modo).
@pytest.mark.parametrize("mode", ["live", "replay"])
async def test_job_skips_an_experiment_cancelled_by_the_admin(calls, mode):
    store = LockStore(True, exp={"id": 7, "status": "error", "error": CANCELLED, "engine_mode": "live"})
    assert await w.experiment_job(_ctx(store, mode=mode), 7) == "cancelled"
    assert calls == [] and store.statuses == []


async def test_job_still_runs_an_experiment_with_another_error(calls):
    store = LockStore(True, exp={"id": 7, "status": "error", "error": "3 of 10 failed runs in baseline",
                                 "engine_mode": "live"})
    assert await w.experiment_job(_ctx(store, mode="live"), 7) == "done" and calls == [7]


# --- M1: una excepción inesperada deja el experimento en error con el motivo (diseño, sección 9) ---
# Sin esto, arq anota la falla y pasa al siguiente trabajo: el experimento se queda `running`, sin motivo ni Resume, y
# el siguiente arranque del worker lo reanuda (y lo paga) sin que nadie lo pida.

async def test_an_unexpected_error_is_recorded_and_raised_again(monkeypatch):
    store = LockStore(True, exp={"id": 7, "status": "running", "engine_mode": "replay"})
    async def broken(exp_id, **kw): raise ValueError("x" * 500)
    monkeypatch.setattr(w, "run_experiment", broken)
    with pytest.raises(ValueError):  # arq anota la falla con su traceback
        await w.experiment_job(_ctx(store), 7)
    assert store.statuses == [(7, "error", None, ("Worker error: ValueError: " + "x" * 500)[:300])]
    assert store.released


async def test_when_the_error_cannot_be_recorded_the_original_one_still_propagates(monkeypatch):
    store = LockStore(True, exp={"id": 7, "status": "running", "engine_mode": "replay"})
    async def db_down(*a, **k): raise psycopg.OperationalError("the connection is lost")
    async def broken(exp_id, **kw): raise ValueError("bad report")
    store.set_status = db_down
    monkeypatch.setattr(w, "run_experiment", broken)
    with pytest.raises(ValueError, match="bad report"):
        await w.experiment_job(_ctx(store), 7)
    assert store.released


def _db_ctx(store, engine) -> dict:
    return {"store": store, "settings": S(), "engine": engine, "extractor": NeverExtractor(), "limiter": NoopLimiter()}


async def _lock_is_free(store, exp_id: int) -> bool:
    async with store.try_lock(exp_id) as acquired:
        return acquired


@pytest.mark.db
async def test_a_report_that_fails_leaves_the_experiment_in_error_with_resume_and_a_quiet_client_page(
        store, tmp_path, monkeypatch):
    eid = await _new(store)
    def broken_report(*a, **k): raise ValueError("bad report")
    monkeypatch.setattr(pipeline, "build_report", broken_report)
    with pytest.raises(ValueError, match="bad report"):
        await w.experiment_job(_db_ctx(store, ScriptedEngine(_brands)), eid)
    e = await store.get_experiment(eid)
    assert (e["status"], e["phase"], e["error"]) == ("error", "report", "Worker error: ValueError: bad report")
    assert await store.resumable_experiment_ids() == []  # espera a Resume: el siguiente arranque no lo corre solo
    assert await _lock_is_free(store, eid)
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        admin = (await c.get(f"/admin/experiments/{eid}")).text
        client = (await c.get(f"/r/{e['public_token']}")).text
    assert f'action="/admin/experiments/{eid}/resume"' in admin and "Worker error: ValueError: bad report" in admin
    assert "This experiment stopped before finishing" in client
    assert "bad report" not in client and "ValueError" not in client and "Worker error" not in client


@pytest.mark.db
@pytest.mark.parametrize("broken", ["pending_runs", "finish_run"])
async def test_a_store_error_mid_experiment_leaves_it_in_error(store, monkeypatch, broken):
    eid = await _new(store)
    lost = psycopg.OperationalError("the connection is lost")
    if broken == "pending_runs":  # Postgres se reinicia justo cuando empiezan las intervenciones
        real = store.pending_runs
        async def flaky(exp_id, kinds, *a, **k):
            if "source" in kinds:
                raise lost
            return await real(exp_id, kinds, *a, **k)
        monkeypatch.setattr(store, "pending_runs", flaky)
        phase = "interventions"
    else:  # a media línea base no se puede guardar una corrida ni anotar su falla (R32): no se lanza nada más
        async def down(*a, **k): raise lost
        monkeypatch.setattr(store, "finish_run", down)
        monkeypatch.setattr(store, "fail_run", down)
        phase = "baseline"
    with pytest.raises(psycopg.OperationalError):
        await w.experiment_job(_db_ctx(store, ScriptedEngine(_brands)), eid)
    e = await store.get_experiment(eid)
    assert (e["status"], e["phase"], e["error"]) == (
        "error", phase, "Worker error: OperationalError: the connection is lost")
    assert await store.resumable_experiment_ids() == [] and await _lock_is_free(store, eid)


@pytest.mark.db
async def test_a_stop_leaves_the_experiment_running_so_the_next_start_resumes_it(store):
    # `docker compose stop worker` o un reinicio cancelan el trabajo (CancelledError): no es una falla del
    # experimento, así que sigue `running` y el siguiente arranque lo reanuda (Review Focus 4).
    eid = await _new(store)
    started = asyncio.Event()

    class Hanging(ScriptedEngine):
        async def run(self, req):
            started.set()
            await asyncio.Event().wait()  # una llamada a la API que no termina antes del paro

    job = asyncio.create_task(w.experiment_job(_db_ctx(store, Hanging(_brands)), eid))
    await started.wait()
    job.cancel()
    with pytest.raises(asyncio.CancelledError):
        await job
    e = await store.get_experiment(eid)
    assert (e["status"], e["phase"], e["error"]) == ("running", "baseline", None)
    assert await store.resumable_experiment_ids() == [eid] and await _lock_is_free(store, eid)


def test_the_queue_uses_the_worker_function_name_and_job_id():
    # arq registra la función con su __name__: la cola (app.queue) encola con ese nombre y el id exp-{id}.
    assert EXPERIMENT_JOB == w.experiment_job.__name__ and job_id(7) == "exp-7"


def test_worker_settings_values():
    s = w.WorkerSettings
    assert s.max_jobs == 1
    assert s.job_timeout == 6 * 3600
    assert s.keep_result == 0
    assert s.functions == [w.experiment_job]
    assert s.on_startup is w.startup
    assert s.on_shutdown is w.shutdown


class FakeRedis:
    def __init__(self, keys=()):
        self.keys, self.calls = set(keys), []
    async def scan_iter(self, match=None):
        prefix = match.rstrip("*")
        for k in sorted(self.keys):
            if k.startswith(prefix):
                yield k
    async def delete(self, key):
        self.calls.append((("delete", key), {}))
        self.keys.discard(key)
    async def enqueue_job(self, *args, **kwargs): self.calls.append((args, kwargs))


class FakeStore:
    def __init__(self, ids):
        self.ids, self.schema_applied, self.closed = ids, False, False
    async def apply_schema(self): self.schema_applied = True
    async def resumable_experiment_ids(self): return self.ids
    async def close(self): self.closed = True


async def test_startup_requeues_resumable_experiments(monkeypatch):
    fake = FakeStore([3, 5])
    async def fake_open(dsn): return fake
    monkeypatch.setattr(w.Store, "open", fake_open)
    monkeypatch.setattr(w, "make_engine", lambda settings: "engine")
    monkeypatch.setattr(w, "make_extractor", lambda settings: "extractor")
    redis = FakeRedis(keys={"arq:in-progress:exp-3", "arq:in-progress:exp-9", "arq:in-progress:other-1", "arq:queue"})
    ctx = {"redis": redis}

    await w.startup(ctx)

    assert fake.schema_applied
    assert ctx["store"] is fake
    assert ctx["engine"] == "engine" and ctx["extractor"] == "extractor"
    assert ctx["settings"] is not None and ctx["limiter"] is not None
    assert redis.keys == {"arq:in-progress:other-1", "arq:queue"}  # solo se borran las llaves de exp-*
    assert redis.calls == [
        (("delete", "arq:in-progress:exp-3"), {}),
        (("delete", "arq:in-progress:exp-9"), {}),
        (("experiment_job", 3), {"_job_id": "exp-3"}),
        (("experiment_job", 5), {"_job_id": "exp-5"}),
    ]


async def test_shutdown_closes_store():
    store = FakeStore([])
    await w.shutdown({"store": store})
    assert store.closed
    await w.shutdown({})  # sin store: no falla
