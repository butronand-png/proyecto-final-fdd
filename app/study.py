"""El estudio público: junta los reportes de las preguntas del estudio (`app.report.build_report`) en una tabla y en
dos listas de efectos, los de las fuentes y los de los placebos.

`aggregate_study` es pura, como `build_report`: no lee la base ni da formato. La página `/study`
(`app.web.study`) escribe las frases y el histograma con lo que devuelve.
"""
from __future__ import annotations

import math

from app.report import LABEL_MOVES

DIGITS = 9  # |diff| se compara redondeado: k/30 − k0/60 de signo contrario difiere a veces solo en el último bit
NO_Q = 2  # en un empate de |diff|, una fuente sin q pierde contra cualquiera que la tenga (q <= 1)


def _top_by_frequency(sources: list[dict]) -> dict | None:
    """La fuente que Claude recuperó más en B0: la de menor `freq_rank`; None si ninguna se recuperó."""
    ranked = [s for s in sources if s["freq_rank"] is not None]
    return min(ranked, key=lambda s: (s["freq_rank"], s["source"])) if ranked else None


def _top_by_effect(sources: list[dict]) -> dict | None:
    """La fuente con el mayor efecto en valor absoluto, redondeado a `DIGITS` decimales para que el ruido de los
    flotantes no decida. Los empates van a la menor q, luego a la más recuperada en B0 (una sin lugar va al final) y
    luego por nombre: si la #1 empata el mayor efecto, es ella. None si ninguna fuente tiene efecto (todas sin
    corridas ok)."""
    measured = [s for s in sources if s["diff"] is not None]
    if not measured:
        return None
    return min(measured, key=lambda s: (-round(abs(s["diff"]), DIGITS), NO_Q if s["q"] is None else s["q"],
                                        math.inf if s["freq_rank"] is None else s["freq_rank"], s["source"]))


def _comparable(sources: list[dict]) -> bool:
    """Si la pregunta entra en la cuenta de `share_top_differs`: la más recuperada en B0 tiene efecto medido (y por
    eso hay un mayor efecto). Si su brazo no tuvo corridas ok, no se sabe si su efecto sería el mayor: la fila sale en
    la tabla, pero no se compara."""
    by_freq = _top_by_frequency(sources)
    return by_freq is not None and by_freq["diff"] is not None


def _detectable(rows: list[dict]) -> int:
    """En cuántas filas el mayor efecto lleva la etiqueta "Moves your rate"."""
    return sum(1 for r in rows if r["top_by_effect_label"] == LABEL_MOVES)


def _brand_display(report: dict) -> str:
    """El nombre a mostrar de la marca analizada (R65): el `display` de su fila, o la marca del reporte si falta."""
    row = next((b for b in report["brands"] if b["brand"] == report["brand"]), None)
    return (row or {}).get("display") or report["brand"]


def _row(report: dict) -> dict:
    sources = report["sources"]
    by_freq, by_effect = _top_by_frequency(sources), _top_by_effect(sources)
    return {
        "query": report["query"],
        "brand": report["brand"],
        "brand_display": _brand_display(report),
        "top_by_frequency": by_freq["source"] if by_freq else None,
        "top_by_effect": by_effect["source"] if by_effect else None,
        "top_by_effect_freq_rank": by_effect["freq_rank"] if by_effect else None,
        "top_by_effect_label": by_effect["label"] if by_effect else None,
        "spearman": report["freq_vs_causal"]["spearman"],
        "max_effect": by_effect["diff"] if by_effect else None,
    }


def aggregate_study(reports: list[dict]) -> dict:
    """Una fila por reporte, en el orden de entrada, y los efectos de todas las fuentes y de todos los placebos.

    `share_top_differs` es la fracción de las preguntas comparadas en las que la fuente con el mayor efecto no es la
    más recuperada en B0; None si no se compara ninguna. Se compara una pregunta si hay un mayor efecto y la #1 por
    frecuencia tiene el suyo (`_comparable`); las demás siguen en `rows`. Junto a ella van los conteos que la forman:
    `n_compared` (m, las comparadas), `n_top_differs` (k, en cuántas difieren), `n_top_detectable` (de las m, en
    cuántas el mayor efecto lleva la etiqueta "Moves your rate") y `n_differs_detectable` (lo mismo, de las k).
    """
    rows = [_row(r) for r in reports]
    compared = [row for row, r in zip(rows, reports, strict=True) if _comparable(r["sources"])]
    differs = [r for r in compared if r["top_by_effect"] != r["top_by_frequency"]]
    return {
        "n_queries": len(reports),
        "rows": rows,
        "real_effects": [s["diff"] for r in reports for s in r["sources"] if s["diff"] is not None],
        "placebo_effects": [p["diff"] for r in reports for p in r["placebos"] if p["diff"] is not None],
        "share_top_differs": len(differs) / len(compared) if compared else None,
        "n_compared": len(compared),
        "n_top_differs": len(differs),
        "n_top_detectable": _detectable(compared),
        "n_differs_detectable": _detectable(differs),
    }
