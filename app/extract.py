"""Extracción de marcas: una segunda llamada barata a Claude con herramienta forzada.

Cada respuesta se convierte en una lista de marcas con etiqueta (`recommended`,
`conditional`, `not_recommended`) y orden de aparición. El reporte cuenta una marca
como recomendada solo si su etiqueta es `recommended`, después de aplicar alias.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

from app.pricing import model_prices, usage_cost, usage_from_sdk

LABELS = ("recommended", "conditional", "not_recommended")
EXTRACT_MAX_TOKENS = 1000

GENERIC = ["password manager", "project management", "email marketing", "accounting", "software",
           "platform", "crm", "app", "inc", "com", "io", "hq", "notes"]


def normalize_brand(name: str) -> str:
    """Minúsculas, sin paréntesis ni signos, y sin sufijos genéricos ("HubSpot CRM" -> "hubspot")."""
    s = re.sub(r"\(.*?\)", " ", name.lower())
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    changed = True
    while changed and " " in s:
        changed = False
        for g in GENERIC:
            if s.endswith(" " + g):
                s = s[: -len(g) - 1].strip()
                changed = True
    return s


@dataclass(frozen=True)
class BrandLabel:
    brand: str  # forma normalizada
    raw: str  # tal como la escribió el modelo
    label: str
    rank: int  # orden de primera aparición, desde 1

    def to_json(self) -> dict:
        return {"brand": self.brand, "raw": self.raw, "label": self.label, "rank": self.rank}


class AliasMap:
    """Tabla de alias: lleva cada variante de un nombre a su forma canónica normalizada."""

    def __init__(self, groups: dict[str, Iterable[str]] | None = None):
        self._to_canon: dict[str, str] = {}
        for canon, aliases in (groups or {}).items():
            c = normalize_brand(canon)
            if not c:
                continue
            for name in (canon, *aliases):
                n = normalize_brand(name)
                if n:
                    self._to_canon.setdefault(n, c)

    def canonical(self, name: str) -> str:
        n = normalize_brand(name)
        return self._to_canon.get(n, n)

    @classmethod
    def for_experiment(cls, brand: str | None, brand_aliases: list[str], competitors: list[str]) -> AliasMap:
        """`competitors` usa el formato "Nombre|alias1|alias2"."""
        groups: dict[str, list[str]] = {}
        if brand and brand.strip():
            groups[brand.strip()] = list(brand_aliases)
        for entry in competitors:
            name, *aliases = [p.strip() for p in entry.split("|")]
            if name:
                groups.setdefault(name, []).extend(a for a in aliases if a)
        return cls(groups)


def recommended_brands(brands: list[dict], aliases: AliasMap) -> set[str]:
    """Formas canónicas de las marcas con etiqueta `recommended`."""
    return {aliases.canonical(b["brand"]) for b in brands if b.get("label") == "recommended"}


BRAND_TOOL = {
    "name": "record_brands",
    "description": "Record every brand or product that the answer mentions, with a label and its order of appearance.",
    "input_schema": {
        "type": "object",
        "properties": {
            "brands": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "brand": {"type": "string"},
                        "label": {"type": "string", "enum": list(LABELS)},
                        "rank": {"type": "integer"},
                    },
                    "required": ["brand", "label", "rank"],
                },
            }
        },
        "required": ["brands"],
    },
}

EXTRACT_PROMPT = (
    "Question asked to an AI assistant: {query}\n\n"
    "<answer>\n{answer}\n</answer>\n\n"
    "List every brand or product that the answer mentions as a product option, in the order in which each "
    "one first appears. Give each one a label:\n"
    "- recommended: the answer presents it as a suitable option for the person who asked. This includes "
    "neutral lists of 'top options'. It also includes recommendations with caveats (for example 'good but "
    "expensive', 'a bit big for small agencies') as long as it is still presented as an option.\n"
    "- conditional: the answer recommends it only for another segment or case (for example 'if you were an "
    "enterprise, use X').\n"
    "- not_recommended: the answer advises against it, or cites it only as a source. Also use this label "
    "for X when the question asks for 'alternatives to X', because X is what the person wants to replace.\n"
    "Use the product's common name (for example 'HubSpot', not 'HubSpot CRM free plan'). Websites that are "
    "only sources are not brands, unless they are also a product. Set rank to 1 for the first brand to "
    "appear, 2 for the next, and so on. If the answer mentions no brands, return an empty list."
)


def _rank_key(item: dict) -> tuple[int, int]:
    r = item.get("rank")
    if isinstance(r, int) and not isinstance(r, bool):
        return (0, r)
    return (1, 0)


def parse_brands(payload) -> list[BrandLabel]:
    """Convierte la entrada de la herramienta en etiquetas. Nunca lanza por entrada mal formada."""
    items = payload.get("brands") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return []
    valid = [i for i in items if isinstance(i, dict) and isinstance(i.get("brand"), str) and i["brand"].strip()]
    valid.sort(key=_rank_key)  # estable: los sin rank válido quedan al final, en su orden original
    out: list[BrandLabel] = []
    seen: set[str] = set()
    for i in valid:
        norm = normalize_brand(i["brand"])
        if not norm or norm in seen:
            continue
        seen.add(norm)
        label = i.get("label")
        if label not in LABELS:
            label = "not_recommended"  # opción conservadora
        out.append(BrandLabel(brand=norm, raw=i["brand"].strip(), label=label, rank=len(out) + 1))
    return out


class ClaudeExtractor:
    def __init__(self, client, *, model: str):
        model_prices(model)  # ValueError antes de cualquier llamada si el modelo no tiene precios (M2)
        self.client = client
        self.model = model

    async def extract(self, query: str, text: str) -> tuple[list[BrandLabel], float]:
        if not text.strip():
            return [], 0.0
        msg = await self.client.messages.create(
            model=self.model,
            max_tokens=EXTRACT_MAX_TOKENS,
            tools=[BRAND_TOOL],
            tool_choice={"type": "tool", "name": "record_brands"},
            messages=[{"role": "user", "content": EXTRACT_PROMPT.format(query=query, answer=text)}],
        )
        # Una lista parcial sesgaría las tasas: mejor fallar.
        if msg.stop_reason in ("max_tokens", "refusal"):
            raise RuntimeError(f"brand extraction ended with stop_reason={msg.stop_reason}")
        cost = usage_cost(usage_from_sdk(msg.usage), self.model)
        for block in msg.content:
            if getattr(block, "type", None) == "tool_use":
                return parse_brands(block.input), cost
        raise RuntimeError("brand extraction returned no record_brands tool call")


class NullExtractor:
    """Modo replay: las corridas grabadas ya traen sus marcas, así que nunca se extrae."""

    async def extract(self, query: str, text: str) -> tuple[list[BrandLabel], float]:
        raise RuntimeError("no brands in replay record")


def make_extractor(settings) -> ClaudeExtractor | NullExtractor:
    if settings.engine_mode == "live":
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required when engine_mode is 'live'")
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key, max_retries=6)
        return ClaudeExtractor(client, model=settings.extract_model)
    return NullExtractor()
