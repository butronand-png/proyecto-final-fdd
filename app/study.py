"""El estudio público: junta los reportes de las preguntas del estudio (`app.report.build_report`) en una tabla y en
dos listas de efectos, los de las fuentes y los de los placebos.

`aggregate_study` es pura, como `build_report`: no lee la base ni da formato. La página `/study`
(`app.web.study`) escribe las frases y el histograma con lo que devuelve.
"""
from __future__ import annotations

from app.report import LABEL_MOVES

NO_Q = 2  # una fuente sin q pierde los empates contra cualquiera que lo tenga (q <= 1)


def _top_by_frequency(sources: list[dict]) -> dict | None:
    """La fuente que Claude recuperó más en B0: la de menor `freq_rank`; None si ninguna se recuperó."""
    ranked = [s for s in sources if s["freq_rank"] is not None]
    return min(ranked, key=lambda s: (s["freq_rank"], s["source"])) if ranked else None


def _top_by_effect(sources: list[dict]) -> dict | None:
    """La fuente con el mayor efecto en valor absoluto; empates por la menor q y luego por nombre. None si ninguna
    fuente tiene efecto (todas sin corridas ok)."""
    measured = [s for s in sources if s["diff"] is not None]
    if not measured:
        return None
    return min(measured, key=lambda s: (-abs(s["diff"]), NO_Q if s["q"] is None else s["q"], s["source"]))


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

    `share_top_differs` es la fracción de las preguntas en las que la fuente con el mayor efecto no es la más
    recuperada en B0, entre las que tienen las dos; None si ninguna las tiene. Junto a ella van los conteos que la
    forman: `n_compared` (esas preguntas), `n_top_differs` (en cuántas difieren) y `n_top_detectable` (en cuántas
    ese mayor efecto lleva la etiqueta "Moves your rate").
    """
    rows = [_row(r) for r in reports]
    compared = [r for r in rows if r["top_by_effect"] is not None and r["top_by_frequency"] is not None]
    differs = sum(1 for r in compared if r["top_by_effect"] != r["top_by_frequency"])
    return {
        "n_queries": len(reports),
        "rows": rows,
        "real_effects": [s["diff"] for r in reports for s in r["sources"] if s["diff"] is not None],
        "placebo_effects": [p["diff"] for r in reports for p in r["placebos"] if p["diff"] is not None],
        "share_top_differs": differs / len(compared) if compared else None,
        "n_compared": len(compared),
        "n_top_differs": differs,
        "n_top_detectable": sum(1 for r in compared if r["top_by_effect_label"] == LABEL_MOVES),
    }
