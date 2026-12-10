"""Exporta las corridas `ok` de un experimento terminado como una grabación para el modo replay.

Uso: uv run python -m scripts.export_replay ID data/replay/demo.jsonl

Escribe una línea JSON por corrida (`query`, `arm_code`, `idx`, `result`) y, en el mismo directorio,
`demo.json` con las entradas del experimento, sus brazos (`arms`, todos, B0 y SB incluidos) y sus notas.
Al repetir la demo en modo replay, `app.demo.apply_recorded_arms` crea esos mismos brazos: así los
placebos no se recalculan con la pila de dominios de ese momento.

Solo exporta experimentos `done` con al menos una corrida `ok`, y la salida debe terminar en `.jsonl`.
Los dos archivos se escriben primero en temporales del mismo directorio y luego se renombran
(`os.replace`): una falla nunca deja una grabación a medias.
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import dataclasses
import json
import os
import tempfile
from pathlib import Path

from app.config import get_settings
from app.engine import RunResult
from app.pricing import Usage
from app.store import Store


def _write_atomically(files: dict[Path, str]) -> None:
    """Escribe cada archivo en un temporal de su directorio y, si todos se escribieron, los renombra."""
    pending: list[tuple[str, Path]] = []
    try:
        for path, text in files.items():
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            pending.append((tmp, path))
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            os.chmod(tmp, 0o644)  # mkstemp crea con 0600; la grabación va al repo y a la imagen
        for tmp, path in pending:
            os.replace(tmp, path)
    except BaseException:
        for tmp, _ in pending:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(tmp)
        raise


async def export_replay(store: Store, exp_id: int, out: Path) -> int:
    """Escribe `out` y `demo.json` junto a él. Devuelve el número de líneas. Lanza `ValueError`."""
    out = Path(out)
    if out.suffix != ".jsonl":  # p. ej. `demo.json`: las entradas pisarían la grabación
        raise ValueError(f"the output must be a .jsonl file, got {out}")
    exp = await store.get_experiment(exp_id)
    if exp is None:
        raise ValueError(f"experiment {exp_id} not found")
    if exp["status"] != "done":
        raise ValueError(f"experiment {exp_id} is not done (status {exp['status']!r}); export it once it is done")
    runs = await store.export_runs(exp_id)
    if not runs:
        raise ValueError(f"experiment {exp_id} has no ok runs to export")
    lines = []
    for r in runs:
        result = RunResult(
            text=r["text"] or "", results=r["results"] or [], cited=r["cited"] or [],
            usage=Usage(r["input_tokens"] or 0, r["output_tokens"] or 0, r["searches"] or 0),
            cost_usd=r["cost_usd"], stop_reason=r["stop_reason"],
            search_errors=r["search_errors"] or [], brands=r["brands"])
        line = {"query": exp["query"], "arm_code": r["code"], "idx": r["idx"], "result": result.to_json()}
        lines.append(json.dumps(line) + "\n")  # escapes ASCII: U+2028/U+2029/U+0085 crudos partirían la línea
    demo = {k: exp[k] for k in ("query", "brand", "brand_aliases", "competitors", "sources")}
    demo["arms"] = [{**dataclasses.asdict(a), "blocked": list(a.blocked)} for a in await store.arm_specs(exp_id)]
    demo["notes"] = exp["notes"]
    out.parent.mkdir(parents=True, exist_ok=True)
    _write_atomically({out: "".join(lines),
                       out.with_name("demo.json"): json.dumps(demo, ensure_ascii=False, indent=2) + "\n"})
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
    print(f"Wrote {n} runs to {args.out} and the inputs to {args.out.with_name('demo.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
