import math, pytest
from app.stats import benjamini_hochberg, cochran_armitage, fisher_two_sided, newcombe_diff, spearman, wilson

def test_wilson():
    assert wilson(8, 10) == pytest.approx((0.4902, 0.9433), abs=1e-4)
    assert wilson(0, 10) == pytest.approx((0.0, 0.2775), abs=1e-4)
    assert wilson(33, 40) == pytest.approx((0.6805, 0.9125), abs=1e-4)
    assert wilson(0, 0) == (0.0, 1.0)

def test_newcombe_matches_newcombe_1998():
    assert newcombe_diff(56, 70, 48, 80) == pytest.approx((0.2, 0.0524, 0.3339), abs=1e-4)

def test_fisher():
    assert fisher_two_sided(3, 1, 1, 3) == pytest.approx(0.4857, abs=1e-4)
    assert fisher_two_sided(33, 7, 4, 26) == pytest.approx(6.466e-9, rel=1e-3)

def test_benjamini_hochberg():
    assert benjamini_hochberg([0.01, 0.04, 0.03, 0.20]) == pytest.approx([0.04, 0.05333, 0.05333, 0.2], abs=1e-5)
    assert benjamini_hochberg([]) == []

def test_cochran_armitage():
    z, p = cochran_armitage([30, 20, 15, 10, 5], [60, 30, 30, 30, 30], [0, 2, 4, 8, 16])
    assert z == pytest.approx(-3.7318, abs=1e-3) and p == pytest.approx(1.901e-4, rel=1e-2)
    assert cochran_armitage([30, 15, 15, 15, 15], [60, 30, 30, 30, 30], [0, 2, 4, 8, 16]) == (0.0, 1.0)
    assert cochran_armitage([0, 0], [10, 10], [0, 2]) == (0.0, 1.0)

def test_spearman():
    assert spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]) == pytest.approx(0.8208, abs=1e-4)
    assert spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0)
    assert math.isnan(spearman([1, 1, 1], [1, 2, 3]))


# --- casos degenerados: las funciones son totales (un brazo sin corridas válidas llega con n = 0)

def test_newcombe_con_un_brazo_vacio_no_lanza():
    d, lo, hi = newcombe_diff(0, 0, 8, 10)
    l2, u2 = wilson(8, 10)
    assert d == pytest.approx(-0.8)
    assert lo == pytest.approx(-0.8 - math.sqrt(0.0 + (u2 - 0.8) ** 2))
    assert hi == pytest.approx(-0.8 + math.sqrt(1.0 + (0.8 - l2) ** 2))
    assert -1.0 <= lo <= d <= hi <= 1.0
    d, lo, hi = newcombe_diff(8, 10, 0, 0)
    assert d == pytest.approx(0.8) and -1.0 <= lo <= d <= hi <= 1.0
    assert newcombe_diff(0, 0, 0, 0) == (0.0, -1.0, 1.0)

def test_wilson_limites_dentro_de_0_1():
    for k, n in [(0, 1), (1, 1), (10, 10), (0, 10)]:
        lo, hi = wilson(k, n)
        assert 0.0 <= lo <= k / n <= hi <= 1.0

def test_fisher_tablas_degeneradas():
    assert fisher_two_sided(0, 0, 0, 0) == 1.0
    assert fisher_two_sided(0, 0, 3, 4) == 1.0   # fila de ceros
    assert fisher_two_sided(3, 4, 0, 0) == 1.0
    assert fisher_two_sided(0, 5, 0, 7) == 1.0   # columna de ceros
    assert fisher_two_sided(5, 0, 7, 0) == 1.0

def test_fisher_simetrica_y_acotada():
    assert fisher_two_sided(1, 3, 3, 1) == pytest.approx(0.4857, abs=1e-4)
    assert fisher_two_sided(5, 5, 5, 5) == 1.0

def test_cochran_armitage_vacio_o_dosis_iguales():
    assert cochran_armitage([], [], []) == (0.0, 1.0)
    assert cochran_armitage([0, 0], [0, 0], [0, 2]) == (0.0, 1.0)
    assert cochran_armitage([3, 7], [10, 10], [1.0, 1.0]) == (0.0, 1.0)
    assert cochran_armitage([3, 7], [10, 10], [0.1, 0.1]) == (0.0, 1.0)

def test_benjamini_hochberg_acotado_y_monotono():
    assert benjamini_hochberg([0.9]) == [0.9]
    q = benjamini_hochberg([0.5, 0.9, 1.0, 0.8])
    assert all(0.0 <= x <= 1.0 for x in q)
    assert benjamini_hochberg([0.001, 0.001]) == pytest.approx([0.001, 0.001])

def test_spearman_serie_corta_o_constante():
    assert math.isnan(spearman([], []))
    assert math.isnan(spearman([1], [2]))
    assert math.isnan(spearman([1, 2, 3], [4, 4, 4]))
    assert spearman([1, 2], [5, 9]) == pytest.approx(1.0)
