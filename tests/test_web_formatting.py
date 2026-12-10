"""Formatos de las páginas (R52): tasas con `pct`, diferencias en puntos con signo, intervalos y valores p."""
import pytest

from app.config import Settings
from app.queue import MemoryQueue
from app.report import LABEL_MOVES, LABEL_NONE, LABEL_POSSIBLE
from app.web.formatting import MINUS, NO_DATA, pct_interval, pts, pts_interval, pvalue, rho, verdict
from app.web.main import create_app


@pytest.mark.parametrize("x, text", [
    (-0.6917, "−69 pts"),
    (0.12, "+12 pts"),
    (0.0, "0 pts"),
    (-0.0, "0 pts"),
    (-0.004, "0 pts"),  # redondea a cero: sin signo
    (0.0049, "0 pts"),
    (-0.825, "−83 pts"),  # la mitad se aleja del cero, como `pct` (0.825 -> "83%")
    (0.005, "+1 pt"),
    (-0.01, "−1 pt"),
    (0.09999999999999998, "+10 pts"),  # 9/30 - 8/40 en flotantes: la misma tolerancia que `pct`
    (1.0, "+100 pts"),
    (-1.0, "−100 pts"),
    (None, "no data"),  # un brazo sin corridas ok (R30)
])
def test_pts(x, text):
    assert pts(x) == text


def test_pts_uses_the_typographic_minus():
    assert pts(-0.5) == f"{MINUS}50 pts" and "-" not in pts(-0.5)
    assert "-" not in pts_interval(-0.5, -0.25)


@pytest.mark.parametrize("lo, hi, text", [
    (-0.83, -0.55, "[−83, −55] pts"),
    (-0.8104, -0.4735, "[−81, −47] pts"),
    (-0.15, 0.11, "[−15, +11] pts"),
    (-0.004, 0.0, "[0, 0] pts"),
    (None, None, "no data"),
])
def test_pts_interval(lo, hi, text):
    assert pts_interval(lo, hi) == text


def test_pct_interval():
    assert pct_interval(0.6805, 0.9125) == "[68%, 91%]"
    assert pct_interval(0.0, 1.0) == "[0%, 100%]"


@pytest.mark.parametrize("p, name, text", [
    (2.793e-10, "p", "p < 0.001"),
    (0.0123, "q", "q = 0.012"),
    (0.001, "p", "p = 0.001"),
    (1.0, "p", "p = 1.000"),
    (None, "q", NO_DATA),
])
def test_pvalue(p, name, text):
    assert pvalue(p, name) == text


@pytest.mark.parametrize("x, text", [
    (-0.004, "0.00"),  # redondea a cero: sin signo
    (-0.4, "−0.40"),
    (0, "0.00"),
    (1, "1.00"),
    (-1, "−1.00"),
    (0.5, "0.50"),
    (None, "no data"),
])
def test_rho(x, text):
    assert rho(x) == text


def test_verdict_names_the_leader_only_in_study_mode():
    assert verdict(LABEL_MOVES) == verdict(LABEL_MOVES, False) == "Moves your rate"
    assert verdict(LABEL_MOVES, True) == "Moves the leader's rate"
    for label in (LABEL_POSSIBLE, LABEL_NONE):  # las otras etiquetas no dicen "your"
        assert verdict(label) == verdict(label, True) == label


def test_the_app_registers_the_formats_as_jinja_filters():
    env = create_app(Settings(_env_file=None), queue=MemoryQueue()).state.templates.env
    template = env.from_string("{{ r|pct }} {{ d|pts }} {{ lo|pts_interval(hi) }} {{ a|pct_interval(b) }} "
                               "{{ p|pvalue }} {{ q|pvalue('q') }} {{ c|rho }} {{ m|verdict(true) }}")
    # autoescape: "<" y "'" van escapados
    assert template.render(r=0.825, d=-0.6917, lo=-0.8104, hi=-0.4735, a=0.6805, b=0.9125, p=0.04, q=1e-9, c=-0.4,
                           m=LABEL_MOVES) == (
        "83% −69 pts [−81, −47] pts [68%, 91%] p = 0.040 q &lt; 0.001 −0.40 Moves the leader&#39;s rate")
