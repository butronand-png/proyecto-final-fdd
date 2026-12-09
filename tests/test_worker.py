from contextlib import asynccontextmanager

import app.worker as w


class LockStore:
    def __init__(self, free): self.free = free
    @asynccontextmanager
    async def try_lock(self, exp_id):
        yield self.free


async def test_job_skips_when_locked(monkeypatch):
    called = []
    async def fake_run(exp_id, **kw): called.append(exp_id); return "done"
    monkeypatch.setattr(w, "run_experiment", fake_run)
    base = {"settings": None, "engine": None, "extractor": None, "limiter": None}
    assert await w.experiment_job({**base, "store": LockStore(False)}, 7) == "busy" and called == []
    assert await w.experiment_job({**base, "store": LockStore(True)}, 7) == "done" and called == [7]


def test_worker_settings_values():
    s = w.WorkerSettings
    assert s.max_jobs == 1
    assert s.job_timeout == 6 * 3600
    assert s.keep_result == 3600
    assert s.functions == [w.experiment_job]
    assert s.on_startup is w.startup
    assert s.on_shutdown is w.shutdown


class FakeRedis:
    def __init__(self): self.calls = []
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
    redis = FakeRedis()
    ctx = {"redis": redis}

    await w.startup(ctx)

    assert fake.schema_applied
    assert ctx["store"] is fake
    assert ctx["engine"] == "engine" and ctx["extractor"] == "extractor"
    assert ctx["settings"] is not None and ctx["limiter"] is not None
    assert redis.calls == [
        (("experiment_job", 3), {"_job_id": "exp-3"}),
        (("experiment_job", 5), {"_job_id": "exp-5"}),
    ]


async def test_shutdown_closes_store():
    store = FakeStore([])
    await w.shutdown({"store": store})
    assert store.closed
    await w.shutdown({})  # sin store: no falla
