"""Kit de etiquetado a mano: muestra 200 respuestas del piloto del día 1.

Uso: uv run python -m scripts.labeling_kit

Escribe en data/labels/:
- muestra.csv: run_key, query, answer, cited_domains (lo que Emiliano lee).
- plantilla.csv: solo el encabezado run_key, brand, label, rank (lo que llena).

La muestra no incluye el campo `brands` del extractor viejo, para que las
etiquetas a mano sean independientes.
"""
import csv
import json
import random
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORRIDAS = ROOT / "spike-dia1" / "datos" / "corridas.jsonl"
OUT_DIR = ROOT / "data" / "labels"

# Copiado de spike-dia1/prueba.py (no se importa ese módulo).
QUERIES = {
    "q1": "What's the best CRM for a small marketing agency?",
    "q2": "What's the best project management software for a startup team of 10 people?",
    "q3": "What is the best password manager for a family?",
    "q4": "What's the best email marketing platform for a small Shopify store?",
    "q5": "What accounting software should a freelancer use?",
    "q6": "What's the best note-taking app for college students?",
}

MUESTRA_COLS = ["run_key", "query", "answer", "cited_domains"]
PLANTILLA_COLS = ["run_key", "brand", "label", "rank"]


def _valid(run: dict) -> bool:
    return (
        not run.get("error")
        and run.get("test") != "cuenta"
        and bool((run.get("text") or "").strip())
    )


def sample_runs(runs: list[dict], n: int, seed: int) -> list[dict]:
    """Muestra estratificada por pregunta (qid), con brazos intercalados.

    Descarta corridas con error, texto vacío o de la prueba "cuenta". Es
    determinista para un `seed` dado.
    """
    rng = random.Random(seed)
    groups: dict[str, list[dict]] = {}
    for run in runs:
        if _valid(run):
            groups.setdefault(run["qid"], []).append(run)

    ordered: dict[str, list[dict]] = {}
    for qid in sorted(groups):
        by_arm: dict[str, list[dict]] = {}
        for run in groups[qid]:
            by_arm.setdefault(run["arm"], []).append(run)
        lists = []
        for arm in sorted(by_arm):
            arm_runs = sorted(by_arm[arm], key=lambda r: r["key"])
            rng.shuffle(arm_runs)
            lists.append(arm_runs)
        ordered[qid] = [r for tanda in zip_longest(*lists) for r in tanda if r is not None]

    sample: list[dict] = []
    for tanda in zip_longest(*ordered.values()):
        for run in tanda:
            if run is not None and len(sample) < n:
                sample.append(run)
        if len(sample) >= n:
            break
    return sample


def main(n: int = 200, seed: int = 20261209) -> None:
    with open(CORRIDAS, encoding="utf-8") as f:
        runs = [json.loads(line) for line in f if line.strip()]
    sample = sample_runs(runs, n, seed)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "muestra.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(MUESTRA_COLS)
        for r in sample:
            w.writerow([
                r["key"],
                QUERIES[r["qid"]],
                r["text"],
                " | ".join(r.get("cited") or []),
            ])
    with open(OUT_DIR / "plantilla.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(PLANTILLA_COLS)
    print(f"{len(sample)} respuestas en {OUT_DIR / 'muestra.csv'}")


if __name__ == "__main__":
    main()
