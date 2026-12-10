"""Prueba si la API respeta el bloqueo por ruta (`blocked_domains` con `host/ruta`). Cuesta dinero.

Uso: uv run python -m scripts.probe_path_blocking [--yes-spend] [--n 10] [--entry HOST/PREFIX] [--query Q]
                                                  [--out data/probes/path_blocking.json]

Siempre imprime primero el plan y el costo estimado (2 x n x 0.0165 USD). Sin --yes-spend sale ahí (no crea
el motor ni lee la llave). Con --yes-spend:
  1. hace n corridas en B0 (sin bloqueos) con la pregunta; n va de 1 a 20;
  2. elige la entrada a bloquear: entre los pares (host, primer segmento de la ruta) de hosts con al menos 2
     segmentos distintos en B0, el que maximiza min(corridas de B0 con la entrada, corridas de B0 con otra
     página del mismo host); empates: más corridas con la entrada y luego orden alfabético. --entry
     HOST/PREFIX la fija a mano;
  3. si ningún host califica (o fallaron todas las corridas de B0), no corre la mitad bloqueada;
  4. si no, hace n corridas bloqueando esa entrada;
  5. escribe en --out el veredicto y la evidencia: las URLs, la fuga y el error de cada corrida, y en
     cuántas corridas de B0 estaba la entrada.

Regla de decisión (con al menos el 80 % de las corridas bloqueadas ok): "does_not_work" (works false) solo si
las fugas son > 2 %. "works" (true) si las fugas son <= 2 % y otra página del MISMO host apareció en alguna
corrida bloqueada. "inconclusive" (works null) si no hubo fugas pero no apareció otra página del host (no se
distingue de bloquear todo el host) o si la entrada nunca apareció en B0 (con --entry); también si no hubo
mitad bloqueada o terminaron pocas corridas bloqueadas. En ese caso el script sale con 1.
"""
from __future__ import annotations

import argparse
import asyncio
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

from app.config import get_settings
from app.domains import Source, block_entries, is_blocked, normalize_source, registrable_domain
from app.engine import RunRequest, RunResult, make_engine
from app.pricing import COST_RUN_SEARCH

ROOT = Path(__file__).resolve().parent.parent
Q1 = "What's the best CRM for a small marketing agency?"
OUT = ROOT / "data" / "probes" / "path_blocking.json"
CONCURRENCY = 5
MAX_LEAK_RATE = 0.02
MIN_OK_SHARE = 0.8  # corridas bloqueadas que deben terminar bien para dar un veredicto
MAX_N = 20


def _host(url: str) -> str:
    """Host en minúsculas sin `www.` inicial; '' si la URL no se puede leer."""
    try:
        host = (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""
    return host[4:] if host.startswith("www.") else host


def _path_pair(url: str) -> tuple[str, str] | None:
    """(host sin `www.`, primer segmento de la ruta), o None si la URL no tiene ruta."""
    try:
        segment = urlsplit(url).path.strip("/").split("/")[0]
    except ValueError:
        return None
    host = _host(url)
    return (host, segment) if host and segment else None


def _urls(run: RunResult) -> list[str]:
    return [x["url"] for x in run.results]


def _other_path(url: str, entry: Source, entries: tuple[str, ...]) -> bool:
    """La URL está en el host de la entrada (sin `www.`) pero fuera del prefijo bloqueado."""
    return _host(url) == entry.host and not is_blocked(url, entries)


def _other_runs(runs: list[RunResult], entry: Source) -> int:
    """En cuántas corridas aparece otra página del host de la entrada, fuera de su prefijo."""
    entries = tuple(block_entries(entry))
    return sum(1 for r in runs if any(_other_path(u, entry, entries) for u in _urls(r)))


def _choose_entry(b0: list[RunResult]) -> Source | None:
    """La entrada a bloquear según la regla del docstring del módulo, o None si ningún host califica.

    Califican los pares (host, primer segmento) de hosts con al menos 2 segmentos distintos: "otras rutas
    vistas" se mide en el host de la entrada. De ellos gana el que maximiza min(corridas con la entrada,
    corridas con otra página del mismo host): hace falta ver ambas cosas para poder concluir algo. Empates:
    más corridas con la entrada, luego (host, segmento) en orden alfabético.
    """
    pair_runs = Counter(p for r in b0 for p in {_path_pair(u) for u in _urls(r)} - {None})
    segments_per_host = Counter(host for host, _ in pair_runs)
    best: tuple[int, int] | None = None
    best_pair: tuple[str, str] | None = None
    for pair in sorted(p for p in pair_runs if segments_per_host[p[0]] >= 2):
        entry_runs = pair_runs[pair]
        score = (min(entry_runs, _other_runs(b0, Source(*pair))), entry_runs)
        if best is None or score > best:  # sorted: a igualdad gana el alfabéticamente primero
            best, best_pair = score, pair
    return Source(*best_pair) if best_pair else None


async def _run_all(engine, reqs: list[RunRequest]) -> tuple[list[RunResult | Exception], float]:
    """Corre con a lo sumo CONCURRENCY a la vez. Devuelve (una salida por petición, en orden; costo total).

    Una corrida que falla devuelve su excepción: el mensaje de la API es parte de lo que la prueba mide.
    """
    sem = asyncio.Semaphore(CONCURRENCY)

    async def one(req: RunRequest) -> RunResult | Exception:
        async with sem:
            try:
                return await engine.run(req)
            except Exception as e:  # una corrida caída no tumba la prueba
                return e

    outs = await asyncio.gather(*(one(r) for r in reqs))
    cost = sum(o.cost_usd if isinstance(o, RunResult) else (getattr(o, "partial_cost_usd", 0.0) or 0.0)
               for o in outs)
    return list(outs), cost


def _record(arm: str, idx: int, out: RunResult | Exception, entries: tuple[str, ...]) -> dict:
    """Evidencia de una corrida. `leaked`: trae una URL bajo la entrada (en B0: la entrada aparece)."""
    if isinstance(out, RunResult):
        urls = _urls(out)
        leaked = any(is_blocked(u, entries) for u in urls) if entries else None
        return {"arm": arm, "idx": idx, "ok": True, "urls": urls, "leaked": leaked, "error": None}
    return {"arm": arm, "idx": idx, "ok": False, "urls": None, "leaked": None, "error": f"{type(out).__name__}: {out}"}


async def run_probe(engine, query: str, n: int = 10, entry: Source | None = None) -> dict:
    """Corre la prueba y devuelve el resultado (ver el docstring del módulo). No lanza por corridas fallidas."""
    if not 1 <= n <= MAX_N:
        raise ValueError(f"n must be between 1 and {MAX_N}, got {n}")
    b0_outs, cost = await _run_all(engine, [RunRequest(query, "B0", i) for i in range(n)])
    b0 = [o for o in b0_outs if isinstance(o, RunResult)]
    if b0 and entry is None:
        entry = _choose_entry(b0)
    entries = tuple(block_entries(entry)) if entry else ()
    pb_outs: list[RunResult | Exception] = []
    if b0 and entry:  # sin B0 o sin entrada, la mitad bloqueada solo gastaría
        pb_outs, cost_pb = await _run_all(engine, [RunRequest(query, "PB", i, blocked=entries) for i in range(n)])
        cost += cost_pb
    pb = [o for o in pb_outs if isinstance(o, RunResult)]

    runs = ([_record("B0", i, o, entries) for i, o in enumerate(b0_outs)]
            + [_record("PB", i, o, entries) for i, o in enumerate(pb_outs)])
    errors = [{"arm": r["arm"], "idx": r["idx"], "error": r["error"]} for r in runs if not r["ok"]]
    b0_entry_runs = sum(1 for r in runs if r["arm"] == "B0" and r["leaked"]) if entry else None
    b0_other_paths_runs = _other_runs(b0, entry) if entry else None
    leak_rate = others = works = None
    if pb:
        leak_rate = sum(1 for r in runs if r["arm"] == "PB" and r["leaked"]) / len(pb)
        others = any(_other_path(u, entry, entries) for o in pb for u in _urls(o))

    if not b0:
        verdict, reason = "inconclusive", f"every B0 run failed ({n} of {n}); nothing was blocked"
    elif entry is None:
        verdict, reason = "inconclusive", ("no domain in the B0 results shows 2 different paths on the same host; "
                                           "choose an entry with --entry HOST/PREFIX")
    elif not pb:
        verdict, reason = "inconclusive", f"every blocked run failed ({len(pb_outs)} of {n}); cannot measure leaks"
    elif len(pb) / n < MIN_OK_SHARE:
        verdict, reason = "inconclusive", (f"only {len(pb)} of {n} blocked runs succeeded; "
                                           f"a verdict needs at least {MIN_OK_SHARE:.0%}")
    else:
        b0_others = b0_other_paths_runs
        tail = f"the entry was in {b0_entry_runs} of {len(b0)} B0 runs"
        if leak_rate > MAX_LEAK_RATE:
            works, verdict = False, "does_not_work"
            reason = f"leak rate {leak_rate:.1%} is above {MAX_LEAK_RATE:.0%}; {tail}"
        elif b0_entry_runs == 0:
            verdict, reason = "inconclusive", ("the entry never appeared in the baseline runs, so a zero leak "
                                               "rate is not evidence")
        elif others:
            works, verdict = True, "works"
            reason = (f"leak rate {leak_rate:.1%} (at most {MAX_LEAK_RATE:.0%}) and other paths on {entry.host} "
                      f"still seen; {tail}")
        else:
            verdict = "inconclusive"
            reason = (f"leak rate {leak_rate:.1%} (at most {MAX_LEAK_RATE:.0%}) but no other path on {entry.host} "
                      "seen in the blocked runs, so blocking the path cannot be told apart from blocking the whole "
                      f"host (other paths of that host were in {b0_others} of {len(b0)} B0 runs); {tail}")

    return {
        "query": query, "entry": entry.label if entry else None,
        "domain": registrable_domain(entry.host) if entry else None,
        "host": entry.host if entry else None, "prefix": entry.path if entry else None,
        "b0_entry_runs": b0_entry_runs, "b0_other_paths_runs": b0_other_paths_runs, "n_per_arm": n, "leak_rate": leak_rate,
        "same_domain_other_paths_seen": others, "works": works, "verdict": verdict, "reason": reason,
        "failed": len(errors), "errors": errors, "cost_usd": cost, "runs": runs,
    }


def _n_runs(text: str) -> int:
    try:
        n = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if not 1 <= n <= MAX_N:
        raise argparse.ArgumentTypeError(f"must be between 1 and {MAX_N}, got {n}")
    return n


def _entry(text: str) -> Source:
    """HOST/PREFIX, normalizado como una fuente del cliente (`normalize_source`)."""
    try:
        src = normalize_source(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e)) from None
    if not src.path:
        raise argparse.ArgumentTypeError(f'"{text}" has no path; use HOST/PREFIX, like blog.example.com/guides')
    return src


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yes-spend", action="store_true", help="llama a la API (gasta dinero)")
    ap.add_argument("--n", type=_n_runs, default=10, help=f"corridas por brazo, de 1 a {MAX_N}")
    ap.add_argument("--entry", type=_entry, metavar="HOST/PREFIX", help="bloquea esta entrada en vez de elegirla")
    ap.add_argument("--query", default=Q1)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)

    target = args.entry.label if args.entry else "the top path prefix chosen from B0"
    print(f"Plan: {2 * args.n} runs ({args.n} in B0, then {args.n} blocking {target}) for\n"
          f"  {args.query!r}\n"
          f"Estimated cost: {2 * args.n * COST_RUN_SEARCH:.2f} USD.")
    if not args.yes_spend:
        print("Pass --yes-spend to call the API.")
        return 0

    settings = get_settings().model_copy(update={"engine_mode": "live"})
    try:
        engine = make_engine(settings)
    except ValueError as e:
        print(e)
        return 1
    result = asyncio.run(run_probe(engine, args.query, args.n, entry=args.entry))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for e in result["errors"]:
        print(f"  failed {e['arm']}#{e['idx']}: {e['error']}")
    if result["verdict"] == "inconclusive":
        print(f"Inconclusive: {result['reason']}. Cost {result['cost_usd']:.4f} USD. Written to {args.out}")
        return 1
    print(f"Blocked {result['entry']}: leak rate {result['leak_rate']:.1%}, other paths on {result['host']} "
          f"still seen: {result['same_domain_other_paths_seen']}, failed runs: {result['failed']}, "
          f"cost {result['cost_usd']:.4f} USD.")
    verdict = "WORKS" if result["works"] else "DOES NOT WORK"
    print(f"Path blocking {verdict}: {result['reason']}. Written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
