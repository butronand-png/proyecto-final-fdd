"""La app web: FastAPI con plantillas Jinja2 y HTMX (incluido en static/vendor, sin CDN).

`create_app` recibe el Store, la cola y el contador de intentos ya hechos (las pruebas los inyectan). Lo que
no viene inyectado lo abre el lifespan: el Store de Postgres y un pool de arq en Redis, que también lleva el
contador de intentos por IP.
"""
from __future__ import annotations

import secrets
from collections.abc import AsyncIterator, Mapping
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

import jinja2
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import APIRouter, Depends, FastAPI, Form, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from app.config import Settings, get_settings
from app.demo import load_demo
from app.inputs import ExperimentInputs, validate_experiment_inputs
from app.pricing import estimate_experiment_runs
from app.queue import ArqQueue, Queue, create_and_enqueue
from app.report import runs_csv
from app.store import CANCELLABLE, Store
from app.web.security import (Hits, MemoryHits, RedisHits, check_password, client_ip, csrf_token, end_session,
                              is_admin, require_admin, start_admin_session, verify_csrf)

WEB_DIR = Path(__file__).parent

LOGIN_LIMIT, LOGIN_WINDOW_S = 10, 60  # más de 10 intentos por minuto desde una IP: 429
FORM_ID_WINDOW_S = 3600  # un form_id lanza un solo experimento; otro envío con él en esta hora no lanza nada
SPEND_NOT_CONFIRMED = "Please confirm the spend to launch a live experiment."
STOPPED = ("done", "error", "paused_budget")  # el progreso deja de actualizarse
RESUMABLE = ("paused_budget", "error")
STATUS_LABELS = {"queued": "Queued", "running": "Running", "done": "Done", "error": "Error",
                 "paused_budget": "Paused: spending cap"}
# Las páginas de error dicen el código y uno de estos mensajes fijos; nunca datos de la petición ni detalles.
ERROR_MESSAGES = {400: "The request was not valid.", 401: "Log in to continue.",
                  403: "This form expired. Reload the page and try again.", 404: "Not found.",
                  429: "Too many attempts. Wait a minute and try again."}


# --- Ayudantes ---

def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _store(request: Request) -> Store:
    return request.app.state.store


def _render(request: Request, name: str, context: dict[str, Any] | None = None, *,
            status_code: int = 200, headers: Mapping[str, str] | None = None) -> Response:
    return request.app.state.templates.TemplateResponse(request, name, context or {}, status_code=status_code,
                                                        headers=headers)


def _see_other(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


async def runs_csv_response(store: Store, exp: dict, filename: str) -> Response:
    """El CSV de corridas (`app.report.runs_csv`) como descarga. Lo sirven el admin y el enlace del cliente."""
    return Response(runs_csv(exp, await store.runs(exp["id"])), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


# --- Acceso ---

auth = APIRouter(prefix="/admin")


def _login_page(request: Request, error: str | None = None, *, status_code: int = 200) -> Response:
    return _render(request, "admin/login.html",
                   {"error": error, "login_enabled": bool(_settings(request).admin_password)}, status_code=status_code)


@auth.get("/login")
async def login_form(request: Request) -> Response:
    if is_admin(request):
        return _see_other("/admin")
    return _login_page(request)


@auth.post("/login")
async def login(request: Request, password: Annotated[str, Form()] = "", csrf: Annotated[str, Form()] = "") -> Response:
    # Cada POST cuenta, aunque traiga mal el token: el límite va antes que todo.
    if not await request.app.state.hits.hit(f"login:{client_ip(request)}", LOGIN_LIMIT, LOGIN_WINDOW_S):
        response = _login_page(request, "Too many attempts. Wait a minute and try again.", status_code=429)
        response.headers["Retry-After"] = str(LOGIN_WINDOW_S)
        return response
    verify_csrf(request, csrf)
    if not check_password(password, _settings(request).admin_password):
        return _login_page(request, "Wrong password.", status_code=401)
    start_admin_session(request)
    return _see_other("/admin")


@auth.post("/logout")
async def logout(request: Request, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    end_session(request)
    return _see_other("/admin/login")


# --- Admin ---

admin = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])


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
    settings = _settings(request)
    return _render(request, "admin/new.html",
                   {"form": form, "form_id": form_id or secrets.token_urlsafe(16), "error": error,
                    "demo_available": _recorded_demo(settings) is not None,
                    **_estimate_context(settings, estimate_form)}, status_code=status_code)


async def _experiment_or_404(request: Request, exp_id: int) -> dict:
    exp = await _store(request).get_experiment(exp_id)
    if exp is None:
        raise HTTPException(404, "Experiment not found")
    return exp


async def _status_context(request: Request, exp: dict) -> dict[str, Any]:
    """Lo que necesita `_progress.html`: avance, si sigue consultando y qué acciones caben en el estado."""
    status = exp["status"]
    return {"exp": exp, "progress": await _store(request).progress(exp["id"]), "polling": status not in STOPPED,
            "can_resume": status in RESUMABLE, "can_cancel": status in CANCELLABLE}


def _back_to(exp_id: int) -> RedirectResponse:
    return _see_other(f"/admin/experiments/{exp_id}")


@admin.get("")
async def experiment_list(request: Request, duplicate: bool = False) -> Response:
    """Con `duplicate=1` llega el envío repetido de un formulario que ya lanzó su experimento: se avisa."""
    return _render(request, "admin/list.html",
                   {"experiments": await _store(request).list_experiments(), "duplicate": duplicate})


@admin.get("/new")
async def new_experiment(request: Request, demo: bool = False) -> Response:
    recorded = _recorded_demo(_settings(request)) if demo else None
    if recorded is None:
        return _new_page(request, ExperimentForm())
    form = _demo_form(recorded)
    return _new_page(request, form, estimate_form=form)


@admin.post("/estimate")
async def estimate(request: Request, form: Annotated[ExperimentForm, Form()]) -> Response:
    """Fragmento de htmx. Un error de validación va en el fragmento con 200: htmx no pega respuestas 4xx."""
    verify_csrf(request, form.csrf)
    return _render(request, "admin/_estimate.html", _estimate_context(_settings(request), form))


@admin.post("/experiments")
async def create_experiment(request: Request, form: Annotated[ExperimentForm, Form()]) -> Response:
    verify_csrf(request, form.csrf)
    settings, store = _settings(request), _store(request)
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
    if not await request.app.state.hits.hit(f"create:{form.form_id}", 1, FORM_ID_WINDOW_S):
        return _see_other("/admin?duplicate=1")
    exp_id, _, _ = await create_and_enqueue(store, request.app.state.queue, settings, inputs)
    return _back_to(exp_id)


@admin.get("/experiments/{exp_id}")
async def experiment_detail(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return _render(request, "admin/detail.html", await _status_context(request, exp))


@admin.get("/experiments/{exp_id}/progress")
async def experiment_progress(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return _render(request, "admin/_progress.html", await _status_context(request, exp))


@admin.post("/experiments/{exp_id}/resume")
async def resume_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    settings, store = _settings(request), _store(request)
    exp = await _experiment_or_404(request, exp_id)
    if exp["status"] not in RESUMABLE:
        return _back_to(exp_id)
    if exp["engine_mode"] != settings.engine_mode:
        # El worker lo rechazaría (y lo marcaría error): mejor decirlo aquí y no encolarlo.
        notice = (f"Not resumed: this experiment was created in {exp['engine_mode']} mode and this server runs in "
                  f"{settings.engine_mode} mode. Resume it from a server in {exp['engine_mode']} mode.")
        return _render(request, "admin/detail.html", {**await _status_context(request, exp), "notice": notice},
                       status_code=409)
    await store.requeue(exp_id)
    await request.app.state.queue.enqueue_experiment(exp_id)
    return _back_to(exp_id)


@admin.post("/experiments/{exp_id}/cancel")
async def cancel_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    await _experiment_or_404(request, exp_id)
    # Un solo UPDATE condicional: si terminó (done) o paró entre la página y el clic, no cambia nada.
    await _store(request).cancel(exp_id)
    return _back_to(exp_id)


@admin.post("/experiments/{exp_id}/publish")
async def publish_experiment(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "",
                             public: Annotated[str, Form()] = "") -> Response:
    """La página manda el estado que quiere (public=1 lista, public=0 quita), no un cambio a ciegas: un doble clic o
    una pestaña vieja repiten el mismo estado en vez de regresarlo."""
    verify_csrf(request, csrf)
    await _experiment_or_404(request, exp_id)
    if public not in ("0", "1"):
        raise HTTPException(400, "public must be 0 or 1")
    await _store(request).set_public(exp_id, public == "1")
    return _back_to(exp_id)


@admin.get("/experiments/{exp_id}/runs.csv")
async def experiment_runs_csv(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return await runs_csv_response(_store(request), exp, f"experiment-{exp_id}-runs.csv")


# --- La app ---

def _error_page(request: Request, status_code: int, headers: Mapping[str, str] | None = None) -> Response:
    message = ERROR_MESSAGES.get(status_code, "Something went wrong.")
    return _render(request, "error.html", {"status_code": status_code, "message": message}, status_code=status_code,
                   headers=headers)


async def _http_error(request: Request, exc: StarletteHTTPException) -> Response:
    """Errores HTTP en HTML, con las cabeceras de la excepción (Retry-After, HX-Redirect, Location)."""
    if exc.status_code < 400:  # el 303 de require_admin: una redirección no lleva página
        return Response(status_code=exc.status_code, headers=exc.headers)
    return _error_page(request, exc.status_code, exc.headers)


async def _invalid_request(request: Request, exc: RequestValidationError) -> Response:
    """Lo que FastAPI respondería con 422 y el detalle en JSON: 400 con el mensaje fijo."""
    return _error_page(request, 400)


def create_app(settings: Settings | None = None, *, store: Store | None = None, queue: Queue | None = None,
               hits: Hits | None = None) -> FastAPI:
    settings = settings or get_settings()
    if hits is None and queue is not None:
        hits = MemoryHits()  # con la cola inyectada no se abre Redis: el contador vive en memoria

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with AsyncExitStack() as stack:
            if app.state.store is None:
                app.state.store = await Store.open(settings.database_url)
                stack.push_async_callback(app.state.store.close)
                await app.state.store.apply_schema()
            if app.state.queue is None:
                pool = await create_pool(RedisSettings.from_dsn(settings.redis_url))
                stack.push_async_callback(pool.aclose)
                app.state.queue = ArqQueue(pool)
                if app.state.hits is None:
                    app.state.hits = RedisHits(pool)  # ArqRedis es un redis.asyncio.Redis
            yield

    # Sin /docs ni /openapi.json: la app sirve páginas, no una API, y Swagger UI se carga de un CDN.
    app = FastAPI(title=settings.product_name, lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings
    app.state.store, app.state.queue, app.state.hits = store, queue, hits
    # autoescape=True en toda plantilla (Starlette solo escapa las .html, .htm y .xml).
    templates = Jinja2Templates(env=jinja2.Environment(loader=jinja2.FileSystemLoader(WEB_DIR / "templates"),
                                                       autoescape=True))
    templates.env.globals.update(product_name=settings.product_name, csrf_token=csrf_token,
                                 status_labels=STATUS_LABELS)
    app.state.templates = templates

    app.add_middleware(SessionMiddleware, secret_key=settings.secret_key,
                       https_only=settings.environment == "prod", same_site="lax")
    app.add_exception_handler(StarletteHTTPException, _http_error)
    app.add_exception_handler(RequestValidationError, _invalid_request)
    app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")

    @app.get("/healthz")
    def healthz() -> dict[str, bool]:
        return {"ok": True}

    app.include_router(auth)
    app.include_router(admin)
    return app
