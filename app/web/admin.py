"""El admin: acceso (`auth_router`) y experimentos (`admin_router`): lista, formulario con estimación, progreso,
reanudar, cancelar, publicar y CSV. Todo bajo /admin; solo el acceso queda abierto sin sesión de admin."""
from __future__ import annotations

import secrets
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from pydantic import BaseModel

from app.config import Settings
from app.demo import load_demo
from app.inputs import ExperimentInputs, validate_experiment_inputs
from app.pricing import estimate_experiment_runs
from app.queue import create_and_enqueue
from app.store import CANCELLABLE
from app.study import is_publishable
from app.web.common import hits_of, queue_of, render, runs_csv_response, see_other, settings_of, store_of
from app.web.security import (check_password, client_ip, end_session, is_admin, require_admin, start_admin_session,
                              verify_csrf)

LOGIN_LIMIT, LOGIN_WINDOW_S = 10, 60  # más de 10 intentos por minuto desde una IP: 429
FORM_ID_WINDOW_S = 3600  # un form_id lanza un solo experimento; otro envío con él en esta hora no lanza nada
SPEND_NOT_CONFIRMED = "Please confirm the spend to launch a live experiment."
STOPPED = ("done", "error", "paused_budget")  # el progreso deja de actualizarse
RESUMABLE = ("paused_budget", "error")
NOT_LISTED = ("Not listed: only study experiments (created by scripts.create_study, with no sources and the baseline "
              "leader as the analyzed brand) can be listed in the study.")


# --- Acceso ---

auth_router = APIRouter(prefix="/admin")


def _login_page(request: Request, error: str | None = None, *, status_code: int = 200) -> Response:
    return render(request, "admin/login.html",
                  {"error": error, "login_enabled": bool(settings_of(request).admin_password)}, status_code=status_code)


@auth_router.get("/login")
async def login_form(request: Request) -> Response:
    if is_admin(request):
        return see_other("/admin")
    return _login_page(request)


@auth_router.post("/login")
async def login(request: Request, password: Annotated[str, Form()] = "", csrf: Annotated[str, Form()] = "") -> Response:
    # Cada POST cuenta, aunque traiga mal el token: el límite va antes que todo.
    if not await hits_of(request).hit(f"login:{client_ip(request)}", LOGIN_LIMIT, LOGIN_WINDOW_S):
        response = _login_page(request, "Too many attempts. Wait a minute and try again.", status_code=429)
        response.headers["Retry-After"] = str(LOGIN_WINDOW_S)
        return response
    verify_csrf(request, csrf)
    if not check_password(password, settings_of(request).admin_password):
        return _login_page(request, "Wrong password.", status_code=401)
    start_admin_session(request)
    return see_other("/admin")


@auth_router.post("/logout")
async def logout(request: Request, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    end_session(request)
    return see_other("/admin/login")


# --- Admin ---

admin_router = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])


class ExperimentForm(BaseModel):
    """El formulario de un experimento tal como llega. Todo campo tiene default: si faltara uno, FastAPI cortaría
    con su error de validación antes de revisar el token (403) o de validar con el mensaje para el usuario (400)."""

    csrf: str = ""
    form_id: str = ""
    query: str = ""
    brand: str = ""
    aliases: str = ""
    competitors: str = ""
    sources: str = ""
    confirm_spend: str = ""  # la casilla del modo live; el navegador la manda solo marcada


def _validate(settings: Settings, form: ExperimentForm) -> ExperimentInputs:
    return validate_experiment_inputs(query=form.query, brand=form.brand, aliases_text=form.aliases,
                                      competitors_text=form.competitors, sources_text=form.sources, settings=settings)


def _estimate_context(settings: Settings, form: ExperimentForm | None) -> dict[str, Any]:
    """Lo que necesita `_estimate.html`: corridas y costo, o el mensaje de validación (sin form: aún nada)."""
    context: dict[str, Any] = {"engine_mode": settings.engine_mode, "max_experiment_usd": settings.max_experiment_usd,
                               "estimate": None, "estimate_error": None}
    if form is None:
        return context
    try:
        inputs = _validate(settings, form)
    except ValueError as e:
        return {**context, "estimate_error": str(e)}
    runs = estimate_experiment_runs(len(inputs.sources), n_b0=settings.n_b0, n_sb=settings.n_sb,
                                    n_arm=settings.n_arm)
    return {**context, "estimate": {"runs": runs, "cost_usd": inputs.est_cost_usd, "study": not inputs.sources}}


def _recorded_demo(settings: Settings) -> dict | None:
    """El `demo.json` de la grabación, solo en modo replay."""
    return load_demo(settings) if settings.engine_mode == "replay" else None


def _demo_form(demo: dict) -> ExperimentForm:
    """Las entradas de la demo en el formulario: fuentes por línea; alias y competidores separados por comas."""
    def text(value: Any) -> str:
        return value if isinstance(value, str) else ""

    def joined(value: Any, sep: str) -> str:
        return sep.join(x for x in value if isinstance(x, str)) if isinstance(value, list) else ""

    return ExperimentForm(query=text(demo.get("query")), brand=text(demo.get("brand")),
                          aliases=joined(demo.get("brand_aliases"), ", "),
                          competitors=joined(demo.get("competitors"), ", "), sources=joined(demo.get("sources"), "\n"))


def _new_page(request: Request, form: ExperimentForm, *, estimate_form: ExperimentForm | None = None,
              form_id: str | None = None, error: str | None = None, status_code: int = 200) -> Response:
    """El formulario, con un form_id nuevo en cada página (o el que se pide conservar): con él, el formulario
    lanza un solo experimento."""
    settings = settings_of(request)
    return render(request, "admin/new.html",
                  {"form": form, "form_id": form_id or secrets.token_urlsafe(16), "error": error,
                   "demo_available": _recorded_demo(settings) is not None,
                   **_estimate_context(settings, estimate_form)}, status_code=status_code)


async def _experiment_or_404(request: Request, exp_id: int) -> dict:
    exp = await store_of(request).get_experiment(exp_id)
    if exp is None:
        raise HTTPException(404, "Experiment not found")
    return exp


async def _status_context(request: Request, exp: dict) -> dict[str, Any]:
    """Lo que necesitan `_progress.html` y la página del experimento: avance, si sigue consultando, qué acciones caben
    en el estado y si se puede listar en el estudio (R90)."""
    status = exp["status"]
    return {"exp": exp, "progress": await store_of(request).progress(exp["id"]), "polling": status not in STOPPED,
            "can_resume": status in RESUMABLE, "can_cancel": status in CANCELLABLE,
            "can_list": is_publishable(exp)}


def _back_to(exp_id: int) -> RedirectResponse:
    return see_other(f"/admin/experiments/{exp_id}")


@admin_router.get("")
async def experiment_list(request: Request, duplicate: bool = False) -> Response:
    """Con `duplicate=1` llega el envío repetido de un formulario que ya lanzó su experimento: se avisa."""
    return render(request, "admin/list.html",
                  {"experiments": await store_of(request).list_experiments(), "duplicate": duplicate})


@admin_router.get("/new")
async def new_experiment(request: Request, demo: bool = False) -> Response:
    recorded = _recorded_demo(settings_of(request)) if demo else None
    if recorded is None:
        return _new_page(request, ExperimentForm())
    form = _demo_form(recorded)
    return _new_page(request, form, estimate_form=form)


@admin_router.post("/estimate")
async def estimate(request: Request, form: Annotated[ExperimentForm, Form()]) -> Response:
    """Fragmento de htmx. Un error de validación va en el fragmento con 200: htmx no pega respuestas 4xx."""
    verify_csrf(request, form.csrf)
    return render(request, "admin/_estimate.html", _estimate_context(settings_of(request), form))


@admin_router.post("/experiments")
async def create_experiment(request: Request, form: Annotated[ExperimentForm, Form()]) -> Response:
    verify_csrf(request, form.csrf)
    settings, store = settings_of(request), store_of(request)
    try:
        inputs = _validate(settings, form)
    except ValueError as e:
        return _new_page(request, form, error=str(e), status_code=400)
    if settings.engine_mode == "live" and not form.confirm_spend:
        # Como el --yes-spend del CLI. Antes de reclamar el form_id: la misma página se corrige y se vuelve a enviar.
        return _new_page(request, form, form_id=form.form_id, error=SPEND_NOT_CONFIRMED, status_code=400)
    if not form.form_id:
        return _new_page(request, form, error="The form is out of date. Check the inputs and launch again.",
                         status_code=400)
    # Un doble clic manda dos POST con el mismo form_id: solo el primero lo reclama (INCR de Redis es atómico).
    # El token CSRF no sirve de llave porque es el mismo en toda la sesión.
    if not await hits_of(request).hit(f"create:{form.form_id}", 1, FORM_ID_WINDOW_S):
        return see_other("/admin?duplicate=1")
    exp_id, _, _ = await create_and_enqueue(store, queue_of(request), settings, inputs)
    return _back_to(exp_id)


@admin_router.get("/experiments/{exp_id}")
async def experiment_detail(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return render(request, "admin/detail.html", await _status_context(request, exp))


@admin_router.get("/experiments/{exp_id}/progress")
async def experiment_progress(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return render(request, "admin/_progress.html", await _status_context(request, exp))


@admin_router.post("/experiments/{exp_id}/resume")
async def resume_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    settings, store = settings_of(request), store_of(request)
    exp = await _experiment_or_404(request, exp_id)
    if exp["status"] not in RESUMABLE:
        return _back_to(exp_id)
    if exp["engine_mode"] != settings.engine_mode:
        # El worker lo rechazaría (y lo marcaría error): mejor decirlo aquí y no encolarlo.
        notice = (f"Not resumed: this experiment was created in {exp['engine_mode']} mode and this server runs in "
                  f"{settings.engine_mode} mode. Resume it from a server in {exp['engine_mode']} mode.")
        return render(request, "admin/detail.html", {**await _status_context(request, exp), "notice": notice},
                      status_code=409)
    await store.requeue(exp_id)
    await queue_of(request).enqueue_experiment(exp_id)
    return _back_to(exp_id)


@admin_router.post("/experiments/{exp_id}/cancel")
async def cancel_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    await _experiment_or_404(request, exp_id)
    # Un solo UPDATE condicional: si terminó (done) o paró entre la página y el clic, no cambia nada.
    await store_of(request).cancel(exp_id)
    return _back_to(exp_id)


@admin_router.post("/experiments/{exp_id}/publish")
async def publish_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "",
                             public: Annotated[str, Form()] = "") -> Response:
    """La página manda el estado que quiere (public=1 lista, public=0 quita), no un cambio a ciegas: un doble clic o
    una pestaña vieja repiten el mismo estado en vez de regresarlo.

    Solo se lista un experimento del estudio (`is_publishable`, R90), aunque el id llegue a mano; quitar uno siempre
    se puede."""
    verify_csrf(request, csrf)
    exp = await _experiment_or_404(request, exp_id)
    if public not in ("0", "1"):
        raise HTTPException(400, "public must be 0 or 1")
    if public == "1" and not is_publishable(exp):
        return render(request, "admin/detail.html", {**await _status_context(request, exp), "notice": NOT_LISTED},
                      status_code=409)
    await store_of(request).set_public(exp_id, public == "1")
    return _back_to(exp_id)


@admin_router.get("/experiments/{exp_id}/runs.csv")
async def experiment_runs_csv(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return await runs_csv_response(store_of(request), exp, f"experiment-{exp_id}-runs.csv")
