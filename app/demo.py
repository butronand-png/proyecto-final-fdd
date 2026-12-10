"""La demo grabada: `demo.json`, junto al archivo de replay, y los brazos que congela.

`scripts/export_replay.py` escribe `demo.json` con las entradas del experimento grabado
(`query`, `brand`, `brand_aliases`, `competitors`, `sources`), sus brazos (`arms`, de la tabla arm, B0 y SB
incluidos) y sus notas. Al repetir la demo en modo replay hay que crear esos mismos brazos antes de encolar:
si el pipeline los calculara de nuevo, los placebos saldrían de la pila de dominios de hoy, que crece con
cada experimento, y sus códigos `PL:<dominio>` ya no estarían en la grabación (ReplayMiss).
"""
from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from app.arms import KINDS, ArmSpec
from app.config import Settings

if TYPE_CHECKING:
    from app.store import Store


def demo_path(settings: Settings) -> Path:
    """`demo.json` en el mismo directorio que el archivo de replay."""
    return Path(settings.replay_path).with_name("demo.json")


def load_demo(settings: Settings) -> dict | None:
    """El contenido de `demo.json`, o None si no existe o no es un objeto JSON válido."""
    try:
        data = json.loads(demo_path(settings).read_text(encoding="utf-8"))
    except (OSError, ValueError):  # ValueError cubre JSON inválido y UTF-8 inválido
        return None
    return data if isinstance(data, dict) else None


def _is_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _is_str_list(x: Any) -> bool:
    return isinstance(x, list) and all(isinstance(s, str) for s in x)


def _arm_spec(a: Any) -> ArmSpec | None:
    """Un brazo de `demo.json` como `ArmSpec`, o None si está mal formado."""
    if not (isinstance(a, dict) and isinstance(a.get("code"), str) and a["code"] and a.get("kind") in KINDS
            and _is_str_list(a.get("blocked")) and (a.get("target") is None or isinstance(a["target"], str))
            and (a.get("dose") is None or _is_int(a["dose"])) and isinstance(a.get("search"), bool)
            and _is_int(a.get("n")) and a["n"] >= 0):
        return None
    return ArmSpec(a["code"], a["kind"], tuple(a["blocked"]), a.get("target"), a.get("dose"), a["search"], a["n"])


async def apply_recorded_arms(store: Store, exp_id: int, *, query: str, sources: Sequence[str],
                              settings: Settings) -> bool:
    """Crea en `exp_id` los brazos grabados en `demo.json` (y agrega sus notas). Devuelve True si los creó.

    Solo actúa en modo replay, si `demo.json` existe, trae brazos bien formados y su pregunta y sus fuentes
    son exactamente `query` y `sources`. Si no, no toca nada y devuelve False (nunca en modo live).
    Se llama después de crear el experimento y antes de encolarlo: con brazos ya creados, el pipeline no
    los vuelve a calcular.
    """
    if settings.engine_mode != "replay":
        return False
    demo = load_demo(settings)
    if demo is None or demo.get("query") != query or demo.get("sources") != list(sources):
        return False
    raw_arms, notes = demo.get("arms"), demo.get("notes", [])
    if not isinstance(raw_arms, list) or not raw_arms or not _is_str_list(notes):
        return False
    specs = [s for s in map(_arm_spec, raw_arms) if s is not None]
    if len(specs) != len(raw_arms):  # uno mal formado: no se aplica ninguno
        return False
    await store.add_notes(exp_id, notes)  # antes que los brazos, como en el pipeline
    await store.ensure_arms(exp_id, specs)
    return True
