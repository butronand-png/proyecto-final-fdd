"""Brazos del experimento: qué dominios bloquea cada brazo.

Función pura: sin red ni base de datos. El pipeline llama a `baseline_arms` antes de B0
y a `intervention_arms` después, con los dominios que recuperó cada corrida de B0.
"""
from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from app.domains import Source, block_entries, registrable_domain

KINDS = ("baseline", "no_search", "source", "dose", "placebo", "placebo_dose")


@dataclass(frozen=True)
class ArmSpec:
    code: str
    kind: str
    blocked: tuple[str, ...]
    target: str | None
    dose: int | None
    search: bool
    n: int


def baseline_arms(n_b0: int, n_sb: int) -> list[ArmSpec]:
    """B0 (búsqueda sin bloqueos) y SB (sin búsqueda)."""
    return [
        ArmSpec("B0", "baseline", (), None, 0, True, n_b0),
        ArmSpec("SB", "no_search", (), None, None, False, n_sb),
    ]


def domain_frequency(b0_domains: list[set[str]]) -> list[tuple[str, int]]:
    """Dominios de B0 por número de corridas en que aparecen (desc), desempata por dominio (asc)."""
    counts = Counter(d for run in b0_domains for d in run)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def _entries(domains: Sequence[str]) -> tuple[str, ...]:
    return tuple(entry for d in domains for entry in block_entries(Source(d)))


def intervention_arms(
    *,
    sources: Sequence[Source],
    b0_domains: list[set[str]],
    pool: Sequence[str],
    seed: str,
    n_arm: int,
    doses: Sequence[int] = (2, 4, 8, 16),
    n_placebos: int = 2,
    placebo_dose: int = 16,
    study_top: int = 5,
) -> tuple[list[ArmSpec], list[str]]:
    """Arma los brazos de intervención y las notas de lo que se omitió o se redujo.

    Orden: SRC, D{k}, PL, P{m}. `seed` (la pregunta) fija el azar de los placebos.
    """
    notes: list[str] = []
    ranked = [d for d, _ in domain_frequency(b0_domains)]

    # 1. SRC: fuentes del cliente, o los dominios más frecuentes de B0 en modo estudio.
    src_list = list(sources) if sources else [Source(d) for d in ranked[:study_top]]
    arms = [
        ArmSpec(f"SRC:{s.label}", "source", tuple(block_entries(s)), s.label, None, True, n_arm)
        for s in src_list
    ]

    # 2. D{k}: los k dominios más frecuentes de B0 bloqueados juntos.
    for k in doses:
        if len(ranked) < k:
            notes.append(f"D{k} skipped: only {len(ranked)} domains retrieved in baseline")
            continue
        arms.append(ArmSpec(f"D{k}", "dose", _entries(ranked[:k]), None, k, True, n_arm))

    # 3. PL y P{m}: placebos del pool que no aparecieron en B0 ni son fuentes del cliente.
    excluded = set(ranked)
    for s in src_list:
        excluded.add(s.host)
        excluded.add(registrable_domain(s.host))
    candidates = sorted(
        d for d in set(pool) if d not in excluded and registrable_domain(d) not in excluded
    )
    order = random.Random(seed).sample(candidates, len(candidates))

    pl_domains = order[:n_placebos]
    if len(candidates) < n_placebos:
        notes.append(f"only {len(pl_domains)} placebo domains available for PL arms")
    for d in pl_domains:
        arms.append(ArmSpec(f"PL:{d}", "placebo", _entries([d]), d, None, True, n_arm))

    p_domains = order[n_placebos:n_placebos + placebo_dose]
    if not p_domains:
        notes.append(f"P{placebo_dose} skipped: no placebo domains left")
    else:
        m = len(p_domains)
        if m < placebo_dose:
            notes.append(f"P{placebo_dose} reduced to P{m}: only {m} placebo domains left")
        arms.append(ArmSpec(f"P{m}", "placebo_dose", _entries(p_domains), None, m, True, n_arm))

    return arms, notes
