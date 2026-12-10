"""Worker de arq: corre un experimento a la vez y reanuda los pendientes al arrancar."""
from __future__ import annotations

import logging

from arq.connections import RedisSettings

from app.config import get_settings
from app.engine import make_engine
from app.extract import make_extractor
from app.limiter import RedisWindowLimiter
from app.pipeline import run_experiment
from app.queue import EXPERIMENT_JOB, job_id
from app.store import Store, is_cancelled

log = logging.getLogger(__name__)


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
        try:
            return await run_experiment(
                exp_id,
                store=store,
                engine=ctx["engine"],
                extractor=ctx["extractor"],
                limiter=ctx["limiter"],
                settings=ctx["settings"],
            )
        except Exception as e:  # CancelledError no: tras un paro o un reinicio sigue `running` y se reanuda solo
            await _record_failure(store, exp_id, e)
            raise  # arq anota la falla con su traceback; el candado se suelta al salir del `async with`


async def _record_failure(store: Store, exp_id: int, e: Exception) -> None:
    """Deja en `error` con el motivo un experimento que falló sin que el pipeline lo esperara (diseño, sección 9):
    arq no reintenta el trabajo, así que sin esto se quedaría `running`, sin motivo ni Resume en el admin, y el
    siguiente arranque del worker lo reanudaría sin que nadie lo pida. Es un intento: si la base tampoco responde, se
    queda como estaba. La página del cliente no muestra el motivo."""
    try:
        await store.set_status(exp_id, "error", error=f"Worker error: {type(e).__name__}: {e}"[:300])
    except Exception:
        log.warning("Could not record the failure of experiment %s", exp_id, exc_info=True)


class WorkerSettings:
    functions = [experiment_job]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    job_timeout = 6 * 3600
    max_jobs = 1
    keep_result = 0  # el estado vive en Postgres; guardar el resultado bloquearía re-encolar el mismo exp-{id}
