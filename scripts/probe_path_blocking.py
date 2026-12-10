"""Prueba si la API respeta el bloqueo por ruta (`blocked_domains` con `dominio/ruta`). Cuesta dinero.

Uso: uv run python -m scripts.probe_path_blocking [--yes-spend] [--n 10] [--query Q]
                                                  [--out data/probes/path_blocking.json]

Sin --yes-spend solo imprime el plan y el costo estimado y sale (no crea el motor ni lee la llave).
Con --yes-spend:
  1. hace n corridas en B0 (sin bloqueos) con la pregunta;
  2. elige el dominio más frecuente y, dentro de él, el primer segmento de ruta más frecuente;
  3. hace n corridas bloqueando `dominio/ruta`;
  4. escribe el resultado en --out.

Regla de decisión: el bloqueo por ruta funciona si las fugas son <= 2 % y otras páginas del mismo
dominio siguen apareciendo en al menos una corrida.
"""
from __future__ import annotations

import argparse
import asyncio
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from app.config import get_settings
from app.domains import Source, block_entries, is_blocked, registrable_domain
from app.engine import RunRequest, RunResult, make_engine
from app.pricing import COST_RUN_SEARCH

ROOT = Path(__file__).resolve().parent.parent
Q1 = "What's the best CRM for a small marketing agency?"
OUT = ROOT / "data" / "probes" / "path_blocking.json"
CONCURRENCY = 5
MAX_LEAK_RATE = 0.02


def _path_pair(url: str) -> tuple[str, str] | None:
    """(host sin `www.`, primer segmento de la ruta), o None si la URL no tiene ruta."""
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    segment = parts.path.strip("/").split("/")[0]
    if not host or not segment:
        return None
    return (host[4:] if host.startswith("www.") else host), segment


def _choose_entry(runs: list[RunResult]) -> tuple[str, str, str]:
    """(dominio registrable, host, segmento) del dominio más frecuente con alguna URL con ruta."""
    per_run = Counter(d for r in runs for d in {registrable_domain(x["url"]) for x in r.results} if d)
    ranked = sorted(per_run, key=lambda d: (-per_run[d], d))
    urls = [x["url"] for r in runs for x in r.results]
    for domain in ranked:
        pairs = Counter(p for u in urls if registrable_domain(u) == domain and (p := _path_pair(u)))
        if pairs:
            (host, segment), _ = min(pairs.items(), key=lambda kv: (-kv[1], kv[0]))
            return domain, host, segment
    raise RuntimeError("no domain in the B0 results has a URL with a path to block")


async def _run_all(engine, reqs: list[RunRequest]) -> tuple[list[RunResult], list[dict], float]:
    """Corre con a lo sumo CONCURRENCY a la vez. Devuelve (corridas buenas, errores, costo total).

    Cada error es {arm, idx, error}: el mensaje de la API es parte de lo que la prueba mide.
    """
    sem = asyncio.Semaphore(CONCURRENCY)

    async def one(req: RunRequest):
        async with sem:
            try:
                return await engine.run(req)
            except Exception as e:  # una corrida caída no tumba la prueba
                return e

    outs = await asyncio.gather(*(one(r) for r in reqs))
    ok = [o for o in outs if isinstance(o, RunResult)]
    errors = [{"arm": r.arm_code, "idx": r.idx, "error": f"{type(o).__name__}: {o}"}
              for r, o in zip(reqs, outs) if not isinstance(o, RunResult)]
    cost = sum(o.cost_usd for o in ok) + sum(getattr(o, "partial_cost_usd", 0.0) for o in outs if not isinstance(o, RunResult))
    return ok, errors, cost


async def run_probe(engine, query: str, n: int = 10) -> dict:
    b0, errors_b0, cost_b0 = await _run_all(engine, [RunRequest(query, "B0", i) for i in range(n)])
    if not b0:
        raise RuntimeError(f"every B0 run failed ({len(errors_b0)} of {n}); nothing to probe. "
                           f"First error: {errors_b0[0]['error'] if errors_b0 else 'n/a'}")
    domain, host, segment = _choose_entry(b0)
    entries = block_entries(Source(host, segment))
    pb, errors_pb, cost_pb = await _run_all(
        engine, [RunRequest(query, "PB", i, blocked=tuple(entries)) for i in range(n)])

    errors = errors_b0 + errors_pb
    base = {"query": query, "entry": Source(host, segment).label, "domain": domain, "prefix": segment,
            "n_per_arm": n, "failed": len(errors), "errors": errors}
    if not pb:  # sin corridas bloqueadas buenas no hay denominador: nunca "works"
        return {**base, "leak_rate": None, "same_domain_other_paths_seen": False, "works": False,
                "cost_usd": cost_b0 + cost_pb}

    leaks = sum(any(is_blocked(x["url"], entries) for x in r.results) for r in pb)
    others = any(registrable_domain(x["url"]) == domain and not is_blocked(x["url"], entries)
                 for r in pb for x in r.results)
    leak_rate = leaks / len(pb)
    return {
        **base, "leak_rate": leak_rate, "same_domain_other_paths_seen": others,
        "works": leak_rate <= MAX_LEAK_RATE and others, "cost_usd": cost_b0 + cost_pb,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yes-spend", action="store_true", help="llama a la API (gasta dinero)")
    ap.add_argument("--n", type=int, default=10, help="corridas por brazo")
    ap.add_argument("--query", default=Q1)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)

    if not args.yes_spend:
        runs = 2 * args.n
        print(f"Plan: {runs} runs ({args.n} in B0, then {args.n} blocking the top path prefix) for\n"
              f"  {args.query!r}\n"
              f"Estimated cost: {runs * COST_RUN_SEARCH:.2f} USD. Pass --yes-spend to call the API.")
        return 0

    settings = get_settings().model_copy(update={"engine_mode": "live"})
    try:
        engine = make_engine(settings)
    except ValueError as e:
        print(e)
        return 1
    result = asyncio.run(run_probe(engine, args.query, args.n))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for e in result["errors"]:
        print(f"  failed {e['arm']}#{e['idx']}: {e['error']}")
    if result["leak_rate"] is None:
        print(f"Every blocked run failed ({result['failed']} failures); cannot measure leaks. "
              f"cost {result['cost_usd']:.4f} USD. Errors written to {args.out}")
        return 1
    verdict = "WORKS" if result["works"] else "DOES NOT WORK"
    print(f"Blocked {result['entry']}: leak rate {result['leak_rate']:.1%}, other paths of {result['domain']} "
          f"still seen: {result['same_domain_other_paths_seen']}, failed runs: {result['failed']}, "
          f"cost {result['cost_usd']:.4f} USD.")
    print(f"Path blocking {verdict} (works = {result['works']}). Written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
