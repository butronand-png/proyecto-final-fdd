"""Importa experimentos terminados desde un volcado JSON (un arreglo de `Store.dump_experiment`).

Uso: uv run python -m scripts.import_reports ARCHIVO.json

Valida todos los volcados antes de insertar alguno: solo acepta experimentos del estudio (`public_study` en true,
R90). Un experimento cuyo public_token ya existe se omite. Sirve para llevar el estudio a otra máquina (la laptop sin
internet, el VPS).
"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from app.config import get_settings
from app.store import Store, validate_dump


async def _import_all(dumps: list[dict]) -> int:
    store = await Store.open(get_settings().database_url)
    try:
        await store.apply_schema()
        return sum([await store.import_experiment(d) for d in dumps])
    finally:
        await store.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path, help="archivo .json con un arreglo de volcados")
    args = ap.parse_args(argv)
    try:
        dumps = json.loads(args.file.read_text(encoding="utf-8"))
        if not isinstance(dumps, list):
            raise ValueError("the file must contain a JSON array of dumps")
        for i, d in enumerate(dumps):
            try:
                validate_dump(d)
            except ValueError as e:
                raise ValueError(f"dump #{i}: {e}") from None
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print(f"Cannot import {args.file}: {e}")
        return 1
    inserted = asyncio.run(_import_all(dumps))
    print(f"Imported {inserted} of {len(dumps)} ({len(dumps) - inserted} already present)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
