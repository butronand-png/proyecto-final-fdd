"""Evalúa el extractor de marcas contra las etiquetas a mano de Emiliano. Cuesta dinero.

Uso: uv run python -m scripts.eval_extraction [--yes-spend]

Sin --yes-spend solo cuenta las respuestas a evaluar, estima el costo y sale (no llama a la API).
Con --yes-spend corre el extractor sobre las respuestas etiquetadas, escribe
data/labels/predicciones.jsonl e imprime precisión, exhaustividad y F1 (meta: F1 >= 0.9).

Se compara, por respuesta, el conjunto de marcas recomendadas del extractor contra el de las
etiquetas a mano. Solo se evalúan los run_key presentes en el CSV de Emiliano (una fila con
`brand` vacío marca una respuesta revisada sin marcas), así que una entrega parcial sirve.
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
from pathlib import Path

from app.extract import ClaudeExtractor, normalize_brand

ROOT = Path(__file__).resolve().parent.parent
LABELS_DIR = ROOT / "data" / "labels"
MUESTRA = LABELS_DIR / "muestra.csv"
ETIQUETAS = LABELS_DIR / "etiquetas_emiliano.csv"
PREDICCIONES = LABELS_DIR / "predicciones.jsonl"

COST_PER_ANSWER = 0.0002  # USD, estimado con Haiku 5.5
CONCURRENCY = 8
LABEL_ES = {"recomendada": "recommended", "condicional": "conditional", "no_recomendada": "not_recommended"}

Pairs = set[tuple[str, str]]


def prf(gold: Pairs, pred: Pairs) -> tuple[float, float, float]:
    """Precisión, exhaustividad y F1. Total: con ambos conjuntos vacíos es (1, 1, 1)."""
    if not gold and not pred:
        return 1.0, 1.0, 1.0
    tp = len(gold & pred)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(gold) if gold else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f1


def estimate_cost(n_answers: int) -> float:
    return n_answers * COST_PER_ANSWER


def read_gold(path: Path) -> tuple[Pairs, set[str]]:
    """Lee las etiquetas a mano. Devuelve los pares (run_key, marca) recomendados y los run_key revisados."""
    gold: Pairs = set()
    keys: set[str] = set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row.get("run_key") or "").strip()
            if not key:
                continue
            keys.add(key)
            brand = (row.get("brand") or "").strip()
            if not brand:
                continue
            raw = (row.get("label") or "").strip().lower()
            if raw not in LABEL_ES:
                raise ValueError(f"unknown label {raw!r} for run_key {key!r}, brand {brand!r}")
            if LABEL_ES[raw] == "recommended":
                gold.add((key, normalize_brand(brand)))
    return gold, keys


def read_muestra(path: Path) -> dict[str, tuple[str, str]]:
    """run_key -> (query, answer)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {r["run_key"]: (r["query"], r["answer"]) for r in csv.DictReader(f)}


async def _extract_all(extractor, items: list[tuple[str, str, str]]) -> dict[str, dict]:
    sem = asyncio.Semaphore(CONCURRENCY)

    async def one(key: str, query: str, answer: str) -> tuple[str, dict]:
        async with sem:
            try:
                labels, cost = await extractor.extract(query, answer)
            except RuntimeError as e:
                return key, {"run_key": key, "brands": None, "cost": 0.0, "error": str(e)}
            return key, {"run_key": key, "brands": [b.to_json() for b in labels], "cost": cost}

    return dict(await asyncio.gather(*(one(*it) for it in items)))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yes-spend", action="store_true", help="llama a la API (gasta dinero)")
    ap.add_argument("--labels", type=Path, default=ETIQUETAS)
    ap.add_argument("--muestra", type=Path, default=MUESTRA)
    ap.add_argument("--out", type=Path, default=PREDICCIONES)
    args = ap.parse_args(argv)

    if not args.labels.exists():
        print(f"Missing labels file: {args.labels}\nThe teammate has not delivered his hand labels yet; "
              "nothing to evaluate.")
        return 0 if not args.yes_spend else 1
    gold, reviewed = read_gold(args.labels)
    muestra = read_muestra(args.muestra)
    keys = [k for k in muestra if k in reviewed]
    missing = sorted(reviewed - set(muestra))
    if missing:
        print(f"Warning: {len(missing)} labeled run_key(s) are not in {args.muestra.name}, e.g. {missing[0]!r}")

    if not args.yes_spend:
        print(f"Would evaluate {len(keys)} answers, estimated cost {estimate_cost(len(keys)):.4f} USD. "
              "Pass --yes-spend to call the API.")
        return 0
    if not keys:
        print("No labeled answers to evaluate.")
        return 1

    from app.config import get_settings

    settings = get_settings()
    if not settings.anthropic_api_key:
        print("ANTHROPIC_API_KEY is required.")
        return 1
    import anthropic

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key, max_retries=6)
    extractor = ClaudeExtractor(client, model=settings.extract_model)
    results = asyncio.run(_extract_all(extractor, [(k, *muestra[k]) for k in keys]))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for k in keys:
            f.write(json.dumps(results[k], ensure_ascii=False) + "\n")

    failed = [k for k in keys if results[k]["brands"] is None]
    ok = {k for k in keys if k not in failed}
    pred: Pairs = {(k, b["brand"]) for k in ok for b in results[k]["brands"] if b["label"] == "recommended"}
    gold_eval = {g for g in gold if g[0] in ok}
    p, r, f1 = prf(gold_eval, pred)
    total = sum(results[k]["cost"] for k in keys)
    print(f"Evaluated {len(ok)} answers, cost {total:.4f} USD. Predictions in {args.out}")
    if failed:
        print(f"WARNING: {len(failed)} answer(s) failed and were left out: {failed}")
    print(f"Precision {p:.3f}  Recall {r:.3f}  F1 {f1:.3f}  (target F1 >= 0.9)")
    print("False positives (predicted, not in gold):")
    for k, b in sorted(pred - gold_eval):
        print(f"  {k}  {b}")
    print("False negatives (in gold, not predicted):")
    for k, b in sorted(gold_eval - pred):
        print(f"  {k}  {b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
