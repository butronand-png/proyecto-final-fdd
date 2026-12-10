"""Formatos de las páginas (Ruling R52): las tasas con `pct` ("83%") y las diferencias en puntos porcentuales con
signo ("−70 pts"), nunca un `pct` de un negativo, que se leería como un cambio relativo.

`create_app` los registra como filtros de Jinja (`pct`, `pts`, `pts_interval`, `pct_interval` y `pvalue`); el
reporte, la metodología y el estudio usan los mismos.
"""
from __future__ import annotations

import math

from app.report import EPS, pct

MINUS = "\u2212"  # el signo menos tipográfico, no el guion
NO_DATA = "no data"  # una diferencia sin corridas ok en su brazo (R30)


def _whole_points(x: float) -> int:
    """Puntos porcentuales enteros con el redondeo de `pct` sobre el valor absoluto (la mitad se aleja del cero)."""
    n = math.floor(abs(x) * 100 + 0.5 + EPS)
    return -n if x < 0 else n


def _signed(n: int) -> str:
    if n > 0:
        return f"+{n}"
    return f"{MINUS}{-n}" if n < 0 else "0"


def pts(x: float | None) -> str:
    """Una diferencia en puntos: "−70 pts", "+12 pts", "+1 pt", "0 pts"; "no data" si no hay."""
    if x is None:
        return NO_DATA
    n = _whole_points(x)
    return f"{_signed(n)} {'pt' if abs(n) == 1 else 'pts'}"


def pts_interval(lo: float | None, hi: float | None) -> str:
    """El intervalo de una diferencia: "[−83, −55] pts"; "no data" si no hay."""
    if lo is None or hi is None:
        return NO_DATA
    return f"[{_signed(_whole_points(lo))}, {_signed(_whole_points(hi))}] pts"


def pct_interval(lo: float, hi: float) -> str:
    """El intervalo de una tasa: "[68%, 91%]"."""
    return f"[{pct(lo)}, {pct(hi)}]"


def pvalue(p: float | None, name: str = "p") -> str:
    """Un valor p o q con tres decimales: "p = 0.042", o "p < 0.001" si es menor; "no data" si no hay."""
    if p is None:
        return NO_DATA
    return f"{name} < 0.001" if p < 0.001 else f"{name} = {p:.3f}"
