"""Crea un experimento y lo encola para el worker. En modo `live` gasta dinero.

Uso: uv run python -m scripts.launch --query Q [--brand B] [--aliases "a, b"] [--competitor C]...
                                     [--source S]... [--yes-spend] [--base-url http://localhost:8000]

Valida las entradas con las mismas reglas del formulario web. En modo `live` (ENGINE_MODE=live) sin
--yes-spend solo imprime la estimación y sale con 1: no abre la base ni la cola. Si no hay marca ni
fuentes, es modo estudio. Imprime el id y la URL del reporte.

En modo `replay`, si `demo.json` (junto a REPLAY_PATH) trae brazos y la misma pregunta y fuentes, crea esos
brazos grabados antes de encolar (`app.demo.apply_recorded_arms`) e imprime si los usó.
"""
from __future__ import annotations

import argparse
import asyncio

from arq import create_pool
from arq.connections import RedisSettings

from app.config import Settings, get_settings
from app.demo import apply_recorded_arms, demo_path
from app.inputs import ExperimentInputs, validate_experiment_inputs
from app.store import Store


async def launch(*, store: Store, queue, settings: Settings, inputs: ExperimentInputs,
                 base_url: str) -> tuple[int, str, bool]:
    """Crea el experimento y lo encola. Devuelve (id, URL del reporte, si usó los brazos grabados de la demo)."""
    exp_id, token = await store.create_experiment(
        query=inputs.query, brand=inputs.brand, brand_aliases=inputs.brand_aliases,
        competitors=inputs.competitors, sources=inputs.sources, engine_mode=settings.engine_mode,
        model=settings.engine_model, tool_version=settings.search_tool_version, est_cost_usd=inputs.est_cost_usd)
    # Antes de encolar: en replay, la demo repite sus brazos grabados aunque la pila de dominios haya crecido.
    recorded = await apply_recorded_arms(store, exp_id, query=inputs.query, sources=inputs.sources,
                                         settings=settings)
    await queue.enqueue_job("experiment_job", exp_id, _job_id=f"exp-{exp_id}")
    return exp_id, f"{base_url.rstrip('/')}/r/{token}", recorded


async def _launch_main(settings: Settings, inputs: ExperimentInputs, base_url: str) -> tuple[int, str, bool]:
    store = await Store.open(settings.database_url)
    try:
        await store.apply_schema()
        queue = await create_pool(RedisSettings.from_dsn(settings.redis_url))
        try:
            return await launch(store=store, queue=queue, settings=settings, inputs=inputs, base_url=base_url)
        finally:
            await queue.aclose()
    finally:
        await store.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", required=True)
    ap.add_argument("--brand", default="")
    ap.add_argument("--aliases", default="", help='alias de la marca separados por comas: "a, b"')
    ap.add_argument("--competitor", action="append", default=[], help="se puede repetir")
    ap.add_argument("--source", action="append", default=[], help="dominio o dominio/ruta; se puede repetir")
    ap.add_argument("--yes-spend", action="store_true", help="confirma el gasto en modo live")
    ap.add_argument("--base-url", default="http://localhost:8000")
    args = ap.parse_args(argv)

    settings = get_settings()
    try:
        inputs = validate_experiment_inputs(
            query=args.query, brand=args.brand, aliases_text=args.aliases,
            competitors_text="\n".join(args.competitor), sources_text="\n".join(args.source), settings=settings)
    except ValueError as e:
        print(e)
        return 1
    if settings.engine_mode == "live" and not args.yes_spend:
        print(f"Live mode: this experiment would cost about {inputs.est_cost_usd:.2f} USD "
              f"(limit {settings.max_experiment_usd:.2f} USD).\nPass --yes-spend to launch it.")
        return 1

    exp_id, url, recorded = asyncio.run(_launch_main(settings, inputs, args.base_url))
    print(f"Experiment {exp_id} queued. Mode: {settings.engine_mode}. "
          f"Estimated cost: {inputs.est_cost_usd:.2f} USD.\nReport: {url}")
    if settings.engine_mode == "replay":
        demo = demo_path(settings)
        print(f"Using the arms recorded in {demo}." if recorded else
              f"Not using recorded arms: {demo} is missing, has no arms, or has another question or sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
