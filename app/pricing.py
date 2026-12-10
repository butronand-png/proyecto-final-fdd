"""Modelo de costos de Claude Haiku 5.5 con búsqueda web. Funciones puras."""
from __future__ import annotations

from dataclasses import dataclass

PRICE_IN = 0.10 / 1e6
PRICE_OUT = 0.50 / 1e6
PRICE_IN_LONG = 0.50 / 1e6
PRICE_OUT_LONG = 2.50 / 1e6
LONG_PROMPT = 100_000  # tokens de entrada por petición
PRICE_SEARCH = 10 / 1000

# Costo medio estimado por corrida (incluye ~1 búsqueda con resultados en el contexto).
# Las dos YA incluyen la extracción de marcas: no se les suma el costo de extraer otra vez.
COST_RUN_SEARCH = 0.0165
COST_RUN_NO_SEARCH = 0.0006


@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    searches: int = 0

    def __add__(self, other: Usage) -> Usage:
        if not isinstance(other, Usage):
            return NotImplemented
        return Usage(
            self.input_tokens + other.input_tokens,
            self.output_tokens + other.output_tokens,
            self.searches + other.searches,
        )


def usage_from_sdk(u) -> Usage:
    """Convierte `usage` del SDK. Atributos ausentes o `None` cuentan como 0."""

    def n(obj, name: str) -> int:
        return getattr(obj, name, None) or 0

    stu = getattr(u, "server_tool_use", None)
    return Usage(
        input_tokens=n(u, "input_tokens") + n(u, "cache_creation_input_tokens") + n(u, "cache_read_input_tokens"),
        output_tokens=n(u, "output_tokens"),
        searches=n(stu, "web_search_requests") if stu is not None else 0,
    )


def usage_cost(u: Usage) -> float:
    """Costo en USD de UNA petición. Si pasa de 100k tokens de entrada, todo va a tarifa alta."""
    long = u.input_tokens > LONG_PROMPT
    p_in, p_out = (PRICE_IN_LONG, PRICE_OUT_LONG) if long else (PRICE_IN, PRICE_OUT)
    return u.input_tokens * p_in + u.output_tokens * p_out + u.searches * PRICE_SEARCH


def _n_intervention_arms(n_sources: int, *, n_doses: int, n_placebos: int, p16: bool, study_top: int) -> int:
    """Brazos de intervención: uno por fuente (`study_top` en modo estudio), las dosis, los PL y P16."""
    return (n_sources or study_top) + n_doses + n_placebos + (1 if p16 else 0)


def estimate_experiment_runs(
    n_sources: int,
    *,
    n_b0: int = 60,
    n_sb: int = 20,
    n_arm: int = 30,
    n_doses: int = 4,
    n_placebos: int = 2,
    p16: bool = True,
    study_top: int = 5,
) -> int:
    """Corridas planeadas: B0, SB y `n_arm` por brazo de intervención. Modo estudio con `n_sources == 0`."""
    arms = _n_intervention_arms(n_sources, n_doses=n_doses, n_placebos=n_placebos, p16=p16, study_top=study_top)
    return n_b0 + n_sb + arms * n_arm


def estimate_experiment_cost(
    n_sources: int,
    *,
    n_b0: int = 60,
    n_sb: int = 20,
    n_arm: int = 30,
    n_doses: int = 4,
    n_placebos: int = 2,
    p16: bool = True,
    study_top: int = 5,
) -> float:
    """Estimación previa del costo. Con `n_sources == 0` (modo estudio) se usan `study_top` fuentes."""
    arms = _n_intervention_arms(n_sources, n_doses=n_doses, n_placebos=n_placebos, p16=p16, study_top=study_top)
    with_search = n_b0 + arms * n_arm
    return with_search * COST_RUN_SEARCH + n_sb * COST_RUN_NO_SEARCH
