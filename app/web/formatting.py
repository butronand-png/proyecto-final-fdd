"""Formatos de las páginas (Ruling R52): las tasas con `pct` ("83%") y las diferencias en puntos porcentuales con
signo ("−70 pts"), nunca un `pct` de un negativo, que se leería como un cambio relativo.

`create_app` los registra como filtros de Jinja (`pct`, `pts`, `pts_interval`, `pct_interval`, `pvalue`, `rho` y
`verdict`); el reporte, la metodología y el estudio usan los mismos.
"""
from __future__ import annotations

import math

from app.report import EPS, LABEL_MOVES, pct

MINUS = "\u2212"  # el signo menos tipográfico, no el guion
NO_DATA = "no data"  # una diferencia sin corridas ok en su brazo (R30)
# En modo estudio nadie escribió la marca analizada (es el líder de B0): la etiqueta no le habla al lector (R64).
STUDY_LABELS = {LABEL_MOVES: "Moves the leader's rate"}


def whole_points(x: float) -> int:
    """Puntos porcentuales enteros con el redondeo de `pct` sobre el valor absoluto (la mitad se aleja del cero)."""
    n = math.floor(abs(x) * 100 + 0.5 + EPS)
    return -n if x < 0 else n


def signed(n: int) -> str:
    """Un entero con su signo: "+5", "−5" (el signo menos tipográfico) o "0"."""
    if n > 0:
        return f"+{n}"
    return f"{MINUS}{-n}" if n < 0 else "0"


def pts(x: float | None) -> str:
    """Una diferencia en puntos: "−70 pts", "+12 pts", "+1 pt", "0 pts"; "no data" si no hay."""
    if x is None:
        return NO_DATA
    n = whole_points(x)
    return f"{signed(n)} {'pt' if abs(n) == 1 else 'pts'}"


def pts_interval(lo: float | None, hi: float | None) -> str:
    """El intervalo de una diferencia: "[−83, −55] pts"; "no data" si no hay."""
    if lo is None or hi is None:
        return NO_DATA
    return f"[{signed(whole_points(lo))}, {signed(whole_points(hi))}] pts"


def pct_interval(lo: float, hi: float) -> str:
    """El intervalo de una tasa: "[68%, 91%]"."""
    return f"[{pct(lo)}, {pct(hi)}]"


def rho(x: float | None) -> str:
    """Una correlación con dos decimales y el signo menos tipográfico ("−0.40"); un cero redondeado va sin signo
    ("0.00", nunca "−0.00"); "no data" si no hay."""
    if x is None:
        return NO_DATA
    text = f"{x:.2f}"
    return "0.00" if text == "-0.00" else text.replace("-", MINUS)


def pvalue(p: float | None, name: str = "p") -> str:
    """Un valor p o q con tres decimales: "p = 0.042", o "p < 0.001" si es menor; "no data" si no hay."""
    if p is None:
        return NO_DATA
    return f"{name} < 0.001" if p < 0.001 else f"{name} = {p:.3f}"


def verdict(label: str, study: bool = False) -> str:
    """El texto de la etiqueta de una fuente. En modo estudio "Moves your rate" se lee "Moves the leader's rate";
    la etiqueta guardada, su clase de CSS y el CSV no cambian."""
    return STUDY_LABELS.get(label, label) if study else label
