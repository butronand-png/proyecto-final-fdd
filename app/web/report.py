"""El reporte del cliente en su enlace secreto: la página (`/r/{token}`) y el CSV de corridas (`/r/{token}/runs.csv`).

El token es el secreto: no hace falta sesión, y `is_public` no cuenta (solo lista el experimento en el estudio).
La página muestra las mediciones del reporte guardado (`app.report.build_report`) y nunca texto de las respuestas
de Claude, así que no lleva citas. Las frases salen de aquí y la plantilla solo las acomoda.
"""
from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from app.extract import AliasMap
from app.report import LABEL_MOVES, LABEL_POSSIBLE, pct
from app.web.common import render, runs_csv_response, store_of
from app.web.formatting import MINUS, pts

report_router = APIRouter(prefix="/r")

# `secrets.token_urlsafe` solo usa estas letras. Lo demás no llega a la base (un NUL haría fallar la consulta).
TOKEN = re.compile(r"[A-Za-z0-9_-]{1,64}")
NONE_MOVED = "None of your sources moved your recommendation rate detectably at this sample size."
NOTHING_TO_COMPARE = "No source moved your rate detectably, so frequency and effect can't be compared yet."
LABEL_CLASSES = {LABEL_MOVES: "moves", LABEL_POSSIBLE: "possible"}  # para el estilo; la otra etiqueta va neutra


async def _experiment_or_404(request: Request, token: str) -> dict:
    exp = await store_of(request).get_experiment_by_token(token) if TOKEN.fullmatch(token) else None
    if exp is None:
        raise HTTPException(404, "Report not found")
    return exp


@report_router.get("/{token}")
async def report_page(request: Request, token: str) -> Response:
    """El reporte si el experimento terminó; si no, solo su avance (R53: con error, que se detuvo)."""
    exp = await _experiment_or_404(request, token)
    context: dict[str, Any] = {"exp": exp, "progress": await store_of(request).progress(exp["id"]), "report": None}
    if exp["status"] == "done":
        if not exp["report"]:
            raise HTTPException(404, "Report not found")  # terminado sin reporte: no hay nada que mostrar
        context.update(report_view(exp, exp["report"]))
    return render(request, "report.html", context)


@report_router.get("/{token}/runs.csv")
async def report_runs_csv(request: Request, token: str) -> Response:
    """El mismo CSV que el admin. Un reporte importado (R39) no trae corridas, así que no tiene CSV."""
    exp = await _experiment_or_404(request, token)
    store = store_of(request)
    if not (await store.progress(exp["id"]))["planned"]:
        raise HTTPException(404, "No runs")
    return await runs_csv_response(store, exp, "runs.csv")


def report_view(exp: dict, report: dict) -> dict[str, Any]:
    """Lo que la plantilla necesita además del reporte: las frases, los nombres a mostrar y la curva de dosis."""
    names, competitors = _brand_names(exp, report)
    study = is_study(report)
    dose = _dose_view(report["dose"], names, study)
    return {
        "report": report,
        "brand": exp["brand"] or report["brand"],  # la marca como la escribió el usuario
        "study": study,
        "headline": headline(report),
        "brands": [_brand_row(b, names, competitors, study) for b in report["brands"]],
        "placebo_line": placebo_line(report["placebos"]),
        "freq_vs_cause": freq_vs_cause(report["freq_vs_causal"]),
        "dose": dose,
        "chart": len(dose["doses"]) > 1,  # con solo B0 no hay curva
        "label_classes": LABEL_CLASSES,
    }


def is_study(report: dict) -> bool:
    """True si la marca analizada es la que eligió el pipeline: la más recomendada en B0 (modo estudio).

    `report["mode"]` dice "study" siempre que no se escribieron fuentes, también con una marca escrita: entonces solo
    se bloquean las 5 fuentes más recuperadas en B0, y la marca sigue siendo la del cliente. En un estudio el pipeline
    toma al líder como marca, así que la fila del cliente es la del líder; si no lo es, la marca la escribió el usuario.
    """
    client = next((b for b in report["brands"] if b["is_client"]), None)
    return report["mode"] == "study" and client is not None and client["is_leader"]


def headline(report: dict) -> str:
    """El titular. Si alguna fuente mueve la tasa, la de mayor efecto: `freq_vs_causal.top_causal`, que sale del
    mismo conjunto (q < 0.10). La tasa de partida es la del cliente en B0; "rose" si el efecto es positivo."""
    moving = [s for s in report["sources"] if s["label"] == LABEL_MOVES]
    if not moving:
        return NONE_MOVED
    top = next((s for s in moving if s["source"] == report["freq_vs_causal"]["top_causal"]), moving[0])
    b0 = next(b["b0"]["rate"] for b in report["brands"] if b["is_client"])
    verb = "rose" if top["diff"] > 0 else "fell"
    return f"Your recommendation rate {verb} from {pct(b0)} to {pct(top['rate'])} when {top['source']} was blocked."


def placebo_line(placebos: list[dict]) -> str | None:
    """El efecto de cada placebo en puntos, con su brazo: "+3 pts (PL:a.com), −2 pts (PL:b.org) and −5 pts (P16)"."""
    if not placebos:
        return None
    items = [f"{pts(p['diff'])} ({p['arm']})" for p in placebos]
    listed = items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"
    return f"Placebo arms (domains Claude did not retrieve for this question) changed your rate by {listed}."


def freq_vs_cause(fvc: dict) -> str:
    """La fuente que más movió la tasa y su lugar por frecuencia en B0, más el Spearman si lo hay. Si ninguna la
    movió no hay qué comparar, y el Spearman no se agrega: contradiría esa frase."""
    top = fvc["top_causal"]
    if top is None:
        return NOTHING_TO_COMPARE
    rank = fvc["top_causal_freq_rank"]
    where = (f"it was #{rank} by how often Claude retrieved it in the baseline" if rank is not None
             else "it was not retrieved in the baseline")
    text = f"{top} moved your rate the most; {where}."
    if fvc["spearman"] is not None:
        text += (" Across the sources Claude retrieved in the baseline, retrieval frequency and effect size had a "
                 f"Spearman correlation of {_rho(fvc['spearman'])}.")
    return text


def _rho(rho: float) -> str:
    """Dos decimales con el signo menos tipográfico ("−0.40"); un cero redondeado va sin signo."""
    text = f"{rho:.2f}"
    return "0.00" if text == "-0.00" else text.replace("-", MINUS)


def _brand_names(exp: dict, report: dict) -> tuple[dict[str, str], set[str]]:
    """El nombre a mostrar de cada marca del reporte, que vienen normalizadas ("hubspot"), y cuáles son competidores.

    La marca del cliente y los competidores van como los escribió el usuario (de un competidor, lo que va antes de
    la barra), reconocidos con la misma regla que `app.report._brands`; el líder que no es competidor conserva su
    nombre del reporte.
    """
    aliases = AliasMap.for_experiment(exp["brand"], exp["brand_aliases"] or [], exp["competitors"] or [])
    names: dict[str, str] = {}
    for entry in exp["competitors"] or []:
        typed = entry.split("|")[0].strip()
        names.setdefault(aliases.canonical(typed), typed)
    competitors = set(names)
    if exp["brand"]:
        names[report["brand"]] = exp["brand"]
    return names, competitors


def _brand_row(b: dict, names: dict[str, str], competitors: set[str], study: bool) -> dict:
    """Una fila de la tabla de marcas. En modo estudio no hay "You": la marca analizada es el líder.

    Los papeles van unidos por " · " con un espacio sin corte antes del punto, para que en pantallas angostas
    una línea nunca empiece con el punto.
    """
    roles = []
    if b["is_client"] and not study:
        roles.append("You")
    if b["brand"] in competitors and not b["is_client"]:
        roles.append("Competitor")
    if b["is_leader"]:
        roles.append("Leader")
    return {"name": names.get(b["brand"], b["brand"]), "roles": "\u00a0· ".join(roles), "b0": b["b0"], "sb": b["sb"]}


def _dose_view(dose: dict, names: dict[str, str], study: bool) -> dict:
    """La curva de dosis con el nombre de cada serie: la marca y su papel, "(you)" o "(leader)". En modo estudio
    la única serie es la del líder (el cliente es el líder): lleva el papel "leader", que también elige su estilo
    en la gráfica."""
    series = []
    for s in dose["series"]:
        role = "leader" if study else s["role"]
        label = f"{names.get(s['brand'], s['brand'])} ({'you' if role == 'client' else 'leader'})"
        series.append({**s, "role": role, "label": label})
    return {"doses": dose["doses"], "series": series}
