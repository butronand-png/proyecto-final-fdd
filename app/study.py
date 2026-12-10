"""El estudio público: qué experimentos pueden salir en él (`is_publishable`) y la agregación de sus reportes
(`app.report.build_report`) en una tabla y en dos listas de efectos, los de las fuentes y los de los placebos.

`aggregate_study` es pura, como `build_report`: no lee la base ni da formato. La página `/study`
(`app.web.study`) escribe las frases y el histograma con lo que devuelve.
"""
from __future__ import annotations

from app.report import LABEL_MOVES, effect_key

# Si una pregunta entra en "In k of m" (R69, R88): se compara, sus fuentes medidas empatan todas en el conteo de B0,
# o le faltan datos.
COMPARED, TIED, NO_DATA = "compared", "tied", "no_data"


def is_study(report: dict) -> bool:
    """True si la marca analizada es la que eligió el pipeline: la más recomendada en B0 (modo estudio).

    `report["mode"]` dice "study" siempre que no se escribieron fuentes, también con una marca escrita: entonces solo
    se bloquean las 5 fuentes más recuperadas en B0, y la marca sigue siendo la del cliente. En un estudio el pipeline
    toma al líder como marca, así que la fila del cliente es la del líder; si no lo es, la marca la escribió el usuario.
    Una marca escrita que resulta ser el líder pasa (el límite aceptado de la Task 14): la página del reporte lo usa
    solo para su texto, y publicar exige además `public_study` (`is_publishable`).
    """
    client = next((b for b in report["brands"] if b["is_client"]), None)
    return report["mode"] == "study" and client is not None and client["is_leader"]


def is_publishable(exp: dict) -> bool:
    """Si el experimento puede salir en el estudio público (R90): en `/study`, con `--publish` y `--export` de
    `scripts/create_study.py` (el archivo va al repo público) y con "List in the study" del admin.

    Solo uno que creó `scripts/create_study.py` (`public_study`) y cuyo reporte es del estudio (`is_study`). El reporte
    solo no basta: un cliente que escribe su marca, sin fuentes, y resulta el líder de B0 deja un reporte igual al de
    un estudio, y publicarlo subiría su pregunta, su marca y el enlace secreto a su reporte (P1).
    """
    return bool(exp["public_study"]) and bool(exp["report"]) and is_study(exp["report"])


def _most_retrieved(sources: list[dict]) -> list[dict]:
    """Las fuentes probadas que Claude recuperó en más corridas de B0, todas las que empatan en ese máximo (R88), por
    nombre; ninguna si B0 no recuperó ninguna. Cuentan también las fuentes sin efecto medido: si una de ellas está en
    la cima, la pregunta no se compara (R69)."""
    retrieved = [s for s in sources if s["b0_runs"]]
    if not retrieved:
        return []
    most = max(s["b0_runs"] for s in retrieved)
    return sorted((s for s in retrieved if s["b0_runs"] == most), key=lambda s: s["source"])


def _top_by_effect(sources: list[dict]) -> dict | None:
    """La fuente con el mayor efecto medido, con la llave del reporte (`effect_key`, R74): en un empate de |diff| gana
    la menor q y luego la más recuperada en B0, así que si una de las más recuperadas empata el mayor efecto, es ella.
    Cuenta todas las fuentes medidas, no solo las detectables (R69, R70). None si ninguna tiene efecto (todas sin
    corridas ok)."""
    measured = [s for s in sources if s["diff"] is not None]
    return min(measured, key=effect_key) if measured else None


def _comparison(sources: list[dict], most: list[dict]) -> str:
    """Si la pregunta entra en la cuenta de `share_top_differs` (R69, R88).

    Le faltan datos (`NO_DATA`) si B0 no recuperó ninguna fuente probada, si una de las más recuperadas no tiene efecto
    medido (no se sabe si el suyo sería el mayor) o si menos de 2 fuentes tienen efecto (no hay con qué comparar). Si
    todas las fuentes medidas empatan en la cima (`TIED`), la frecuencia no distingue a ninguna. En los demás casos se
    compara: las más recuperadas son menos que las medidas."""
    measured = [s for s in sources if s["diff"] is not None]
    if not most or len(measured) < 2 or any(s["diff"] is None for s in most):
        return NO_DATA
    return TIED if len(most) == len(measured) else COMPARED


def _detectable(rows: list[dict]) -> int:
    """En cuántas filas el mayor efecto lleva la etiqueta "Moves your rate"."""
    return sum(1 for r in rows if r["top_by_effect_label"] == LABEL_MOVES)


def _brand_display(report: dict, brand: str) -> str:
    """El nombre a mostrar de una marca del reporte (R65): el `display` de su fila, o la marca si falta."""
    row = next((b for b in report["brands"] if b["brand"] == brand), None)
    return (row or {}).get("display") or brand


def _row(report: dict) -> dict:
    sources = report["sources"]
    most, by_effect = _most_retrieved(sources), _top_by_effect(sources)
    return {
        "query": report["query"],
        "brand": report["brand"],
        "brand_display": _brand_display(report, report["brand"]),
        "leader_ties": [_brand_display(report, b) for b in report["leader_ties"]],  # R89
        "n_b0": report["n_b0"],
        "most_retrieved": [s["source"] for s in most],
        "most_retrieved_runs": most[0]["b0_runs"] if most else None,
        "top_by_effect": by_effect["source"] if by_effect else None,
        "top_by_effect_freq_rank": by_effect["freq_rank"] if by_effect else None,
        "top_by_effect_freq_tied": by_effect["freq_tied"] if by_effect else False,
        "top_by_effect_b0_runs": by_effect["b0_runs"] if by_effect else None,
        "top_by_effect_label": by_effect["label"] if by_effect else None,
        "spearman": report["freq_vs_causal"]["spearman"],
        "max_effect": by_effect["diff"] if by_effect else None,
        "comparison": _comparison(sources, most),
    }


def aggregate_study(reports: list[dict]) -> dict:
    """Una fila por reporte, en el orden de entrada, y los efectos de todas las fuentes y de todos los placebos.

    `share_top_differs` es la fracción de las preguntas comparadas en las que la fuente con el mayor efecto no está
    entre las más recuperadas en B0 (R88); None si no se compara ninguna. Una pregunta se compara según `_comparison`;
    las demás siguen en `rows`. Junto a ella van los conteos que la forman: `n_compared` (m, las comparadas),
    `n_top_differs` (k, en cuántas difieren), `n_tied` (las que no se comparan porque sus fuentes medidas empatan en
    el conteo de B0), `n_top_detectable` (de las m, en cuántas el mayor efecto lleva la etiqueta "Moves your rate") y
    `n_differs_detectable` (lo mismo, de las k).
    """
    rows = [_row(r) for r in reports]
    compared = [row for row in rows if row["comparison"] == COMPARED]
    differs = [r for r in compared if r["top_by_effect"] not in r["most_retrieved"]]
    return {
        "n_queries": len(reports),
        "rows": rows,
        "real_effects": [s["diff"] for r in reports for s in r["sources"] if s["diff"] is not None],
        "placebo_effects": [p["diff"] for r in reports for p in r["placebos"] if p["diff"] is not None],
        "share_top_differs": len(differs) / len(compared) if compared else None,
        "n_compared": len(compared),
        "n_top_differs": len(differs),
        "n_tied": sum(1 for row in rows if row["comparison"] == TIED),
        "n_top_detectable": _detectable(compared),
        "n_differs_detectable": _detectable(differs),
    }
