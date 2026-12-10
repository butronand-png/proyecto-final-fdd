"""Worker de arq: corre un experimento a la vez y reanuda los pendientes al arrancar."""
from __future__ import annotations

from arq.connections import RedisSettings

from app.config import get_settings
from app.engine import make_engine
from app.extract import make_extractor
from app.limiter import RedisWindowLimiter
from app.pipeline import run_experiment
from app.queue import EXPERIMENT_JOB, job_id
from app.store import Store, is_cancelled


async def startup(ctx: dict) -> None:
    settings = get_settings()
    store = await Store.open(settings.database_url)
    await store.apply_schema()
    ctx["settings"] = settings
    ctx["store"] = store
    ctx["engine"] = make_engine(settings)
    ctx["extractor"] = make_extractor(settings)
    ctx["limiter"] = RedisWindowLimiter(ctx["redis"], settings.runs_per_minute)
    # Tras una caída dura (OOM, SIGKILL) arq deja la llave `in-progress` hasta ~6 h y bloquearía el re-encolado.
    # Es seguro borrarla: hay un solo worker con max_jobs=1 y, aun con dos, try_lock devuelve "busy".
    async for key in ctx["redis"].scan_iter(match="arq:in-progress:exp-*"):
        await ctx["redis"].delete(key)
    # Tras una caída o reinicio: re-encola lo que quedó `queued` o `running` (arq deduplica por _job_id).
    for exp_id in await store.resumable_experiment_ids():
        await ctx["redis"].enqueue_job(EXPERIMENT_JOB, exp_id, _job_id=job_id(exp_id))


async def shutdown(ctx: dict) -> None:
    store = ctx.get("store")
    if store is not None:
        await store.close()


async def experiment_job(ctx: dict, exp_id: int) -> str:
    store = ctx["store"]
    # Candado de Postgres por experimento: dos workers nunca corren (ni pagan) el mismo experimento.
    async with store.try_lock(exp_id) as acquired:
        if not acquired:
            return "busy"
        exp = await store.get_experiment(exp_id)
        if exp is None:
            return "missing"
        # `docker compose stop worker` corta el trabajo y arq lo deja en la cola para correrlo al arrancar. Si el
        # admin lo canceló entre tanto (R51), no se corre: sigue en error hasta que alguien lo reanude.
        if is_cancelled(exp):
            return "cancelled"
        # Un experimento sin terminar creado con otro motor (p. ej. una prueba en replay) no se reanuda aquí:
        # un worker en vivo lo correría, y lo pagaría, con las llamadas de otro modo. run_experiment reanuda
        # todo estado distinto de done (paused_budget y error incluidos), así que la guarda los cubre todos.
        worker_mode = ctx["settings"].engine_mode
        if exp["status"] != "done" and exp["engine_mode"] != worker_mode:
            await store.set_status(
                exp_id, "error",
                error=(f"Engine mode mismatch: the experiment was created in {exp['engine_mode']} mode "
                       f"and this worker runs in {worker_mode} mode."))
            return "mode_mismatch"
        return await run_experiment(
            exp_id,
            store=store,
            engine=ctx["engine"],
            extractor=ctx["extractor"],
            limiter=ctx["limiter"],
            settings=ctx["settings"],
        )


class WorkerSettings:
    functions = [experiment_job]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    job_timeout = 6 * 3600
    max_jobs = 1
    keep_result = 0  # el estado vive en Postgres; guardar el resultado bloquearía re-encolar el mismo exp-{id}
