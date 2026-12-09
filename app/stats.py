"""Estadística pura (solo `math`): intervalos de Wilson y Newcombe, Fisher, BH, Cochran-Armitage y Spearman.

Todas las funciones son totales: con conteos degenerados (por ejemplo un brazo cuyas
corridas fallaron todas, n = 0) devuelven un valor neutro en lugar de lanzar.
"""

import math

Z = 1.959963984540054  # cuantil 0.975 de la normal estándar


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Intervalo de Wilson para una proporción k/n. Con n == 0 devuelve (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    # el redondeo puede dejar el límite apenas del lado equivocado de p (p. ej. k == n): se corrige
    return (max(0.0, min(p, c - h)), min(1.0, max(p, c + h)))


def newcombe_diff(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """Diferencia p1 - p2 con su intervalo (método 10 de Newcombe, 1998).

    Un brazo con n == 0 cuenta como p = 0.0 con intervalo de Wilson (0.0, 1.0).
    """
    p1 = k1 / n1 if n1 > 0 else 0.0
    p2 = k2 / n2 if n2 > 0 else 0.0
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return (d, max(-1.0, lo), min(1.0, hi))


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Prueba exacta de Fisher de dos colas para [[a, b], [c, d]].

    Suma las tablas con probabilidad menor o igual a la observada. La comparación se
    hace con los pesos enteros comb(r1, x) * comb(r2, c1 - x), sin tolerancia en flotantes.
    Si una fila, una columna o toda la tabla es de ceros, devuelve 1.0.
    """
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    n = r1 + r2
    if min(r1, r2, c1, c2) <= 0:
        return 1.0

    def weight(x: int) -> int:
        return math.comb(r1, x) * math.comb(r2, c1 - x)

    w_obs = weight(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    total = sum(w for x in range(lo, hi + 1) if (w := weight(x)) <= w_obs)
    return min(1.0, total / math.comb(n, c1))


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    """q-values de Benjamini-Hochberg, en el orden original. Acotados a 1.0."""
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i], reverse=True)
    q = [0.0] * m
    running = 1.0
    for pos, i in enumerate(order):
        rank = m - pos
        running = min(running, pvals[i] * m / rank)
        q[i] = running
    return q


def cochran_armitage(ks: list[int], ns: list[int], doses: list[float]) -> tuple[float, float]:
    """Prueba de tendencia de Cochran-Armitage. Devuelve (z, p) de dos colas.

    Con N == 0 o varianza 0 (sin casos, todos los casos o una sola dosis) devuelve (0.0, 1.0).
    """
    if not (len(ks) == len(ns) == len(doses)):
        raise ValueError("ks, ns y doses deben tener la misma longitud")
    big_n = sum(ns)
    if big_n <= 0:
        return (0.0, 1.0)
    p_bar = sum(ks) / big_n
    t = sum(ti * (ki - ni * p_bar) for ki, ni, ti in zip(ks, ns, doses))
    sum_nt2 = sum(ni * ti * ti for ni, ti in zip(ns, doses))
    spread = sum_nt2 - sum(ni * ti for ni, ti in zip(ns, doses)) ** 2 / big_n
    # con dosis iguales `spread` es 0 salvo por error de redondeo: se compara contra la escala
    if spread <= 1e-12 * max(1.0, sum_nt2) or p_bar <= 0.0 or p_bar >= 1.0:
        return (0.0, 1.0)
    z = t / math.sqrt(p_bar * (1 - p_bar) * spread)
    return (z, min(1.0, math.erfc(abs(z) / math.sqrt(2))))


def ranks(xs: list[float]) -> list[float]:
    """Rangos (desde 1) con el promedio en los empates."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float:
    """Correlación de rangos de Spearman. nan si hay menos de 2 puntos o una serie es constante."""
    if len(x) != len(y):
        raise ValueError("x e y deben tener la misma longitud")
    if len(x) < 2:
        return float("nan")
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    if den == 0:
        return float("nan")
    return max(-1.0, min(1.0, num / den))
