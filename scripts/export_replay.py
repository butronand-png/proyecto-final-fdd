"""Exporta las corridas `ok` de un experimento como una grabación para el modo replay.

Uso: uv run python -m scripts.export_replay ID data/replay/demo.jsonl

Escribe una línea JSON por corrida (`query`, `arm_code`, `idx`, `result`) y, junto a ella, un `.json`
con las entradas del experimento (`demo.jsonl` -> `demo.json`).
"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from app.config import get_settings
from app.engine import RunResult
from app.pricing import Usage
from app.store import Store


async def export_replay(store: Store, exp_id: int, out: Path) -> int:
    """Escribe `out` y `out.with_suffix(".json")`. Devuelve el número de líneas."""
    exp = await store.get_experiment(exp_id)
    if exp is None:
        raise ValueError(f"experiment {exp_id} not found")
    runs = await store.export_runs(exp_id)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for r in runs:
            result = RunResult(
                text=r["text"] or "", results=r["results"] or [], cited=r["cited"] or [],
                usage=Usage(r["input_tokens"] or 0, r["output_tokens"] or 0, r["searches"] or 0),
                cost_usd=r["cost_usd"], stop_reason=r["stop_reason"],
                search_errors=r["search_errors"] or [], brands=r["brands"])
            line = {"query": exp["query"], "arm_code": r["code"], "idx": r["idx"], "result": result.to_json()}
            f.write(json.dumps(line) + "\n")  # escapes ASCII: U+2028/U+2029/U+0085 crudos partirían la línea
    inputs = {k: exp[k] for k in ("query", "brand", "brand_aliases", "competitors", "sources")}
    out.with_suffix(".json").write_text(
        json.dumps(inputs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(runs)


async def _main(exp_id: int, out: Path) -> int:
    store = await Store.open(get_settings().database_url)
    try:
        return await export_replay(store, exp_id, out)
    finally:
        await store.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", type=int, help="id del experimento")
    ap.add_argument("out", type=Path, help="archivo .jsonl de salida")
    args = ap.parse_args(argv)
    try:
        n = asyncio.run(_main(args.id, args.out))
    except ValueError as e:
        print(e)
        return 1
    print(f"Wrote {n} runs to {args.out} and the inputs to {args.out.with_suffix('.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
