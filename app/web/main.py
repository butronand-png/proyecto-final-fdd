"""La app web: FastAPI con plantillas Jinja2 y HTMX (incluido en static/vendor, sin CDN).

`create_app` recibe el Store, la cola y el contador de intentos ya hechos (las pruebas los inyectan). Lo que
no viene inyectado lo abre el lifespan: el Store de Postgres y un pool de arq en Redis, que también lleva el
contador de intentos por IP.
"""
from __future__ import annotations

import secrets
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, Protocol

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import APIRouter, Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from app.config import Settings, get_settings
from app.demo import apply_recorded_arms, load_demo
from app.inputs import ExperimentInputs, validate_experiment_inputs
from app.pricing import estimate_experiment_runs
from app.report import runs_csv
from app.store import CANCELLED, Store
from app.web.security import (Hits, MemoryHits, RedisHits, check_password, client_ip, csrf_token, end_session,
                              is_admin, require_admin, start_admin_session, verify_csrf)

WEB_DIR = Path(__file__).parent

LOGIN_LIMIT, LOGIN_WINDOW_S = 10, 60  # más de 10 intentos por minuto desde una IP: 429
FORM_ID_WINDOW_S = 3600  # un form_id lanza un solo experimento; otro envío con él en esta hora no lanza nada
STOPPED = ("done", "error", "paused_budget")  # el progreso deja de actualizarse
RESUMABLE = ("paused_budget", "error")
CANCELLABLE = ("queued", "running", "paused_budget")
STATUS_LABELS = {"queued": "Queued", "running": "Running", "done": "Done", "error": "Error",
                 "paused_budget": "Paused: spending cap"}


class Queue(Protocol):
    async def enqueue_experiment(self, exp_id: int) -> None: ...


class ArqQueue:
    """La cola de arq, con el trabajo y el id (`exp-{id}`) que espera el worker; arq no repite un id en cola."""

    def __init__(self, pool) -> None:
        self._pool = pool

    async def enqueue_experiment(self, exp_id: int) -> None:
        await self._pool.enqueue_job("experiment_job", exp_id, _job_id=f"exp-{exp_id}")


class MemoryQueue:
    """Cola en memoria para las pruebas: guarda los ids encolados en `.ids`."""

    def __init__(self) -> None:
        self.ids: list[int] = []

    async def enqueue_experiment(self, exp_id: int) -> None:
        self.ids.append(exp_id)


# --- Ayudantes ---

def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _store(request: Request) -> Store:
    return request.app.state.store


def _render(request: Request, name: str, context: dict[str, Any] | None = None, *,
            status_code: int = 200) -> Response:
    return request.app.state.templates.TemplateResponse(request, name, context or {}, status_code=status_code)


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
    """El formulario de un experimento tal como llega. Todo campo tiene default: si faltara uno, FastAPI
    respondería 422 antes de revisar el token (403) o de validar con el mensaje para el usuario (400)."""

    csrf: str = ""
    form_id: str = ""
    query: str = ""
    brand: str = ""
    aliases: str = ""
    competitors: str = ""
    sources: str = ""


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
              error: str | None = None, status_code: int = 200) -> Response:
    """El formulario, con un form_id nuevo en cada página: con él, el formulario lanza un solo experimento."""
    settings = _settings(request)
    return _render(request, "admin/new.html",
                   {"form": form, "form_id": secrets.token_urlsafe(16), "error": error,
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
    if not form.form_id:
        return _new_page(request, form, error="The form is out of date. Check the inputs and launch again.",
                         status_code=400)
    # Un doble clic manda dos POST con el mismo form_id: solo el primero lo reclama (INCR de Redis es atómico).
    # El token CSRF no sirve de llave porque es el mismo en toda la sesión.
    if not await request.app.state.hits.hit(f"create:{form.form_id}", 1, FORM_ID_WINDOW_S):
        return _see_other("/admin?duplicate=1")
    exp_id, _ = await store.create_experiment(
        query=inputs.query, brand=inputs.brand, brand_aliases=inputs.brand_aliases, competitors=inputs.competitors,
        sources=inputs.sources, engine_mode=settings.engine_mode, model=settings.engine_model,
        tool_version=settings.search_tool_version, est_cost_usd=inputs.est_cost_usd)
    # Antes de encolar: en replay, la demo repite sus brazos grabados aunque la pila de dominios haya crecido.
    await apply_recorded_arms(store, exp_id, query=inputs.query, sources=inputs.sources, settings=settings)
    await request.app.state.queue.enqueue_experiment(exp_id)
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
    exp = await _experiment_or_404(request, exp_id)
    if exp["status"] in CANCELLABLE:
        await _store(request).set_status(exp_id, "error", error=CANCELLED)
    return _back_to(exp_id)


@admin.post("/experiments/{exp_id}/publish")
async def toggle_public(request: Request, exp_id: int, csrf: Annotated[str, Form()] = "") -> Response:
    verify_csrf(request, csrf)
    exp = await _experiment_or_404(request, exp_id)
    await _store(request).set_public(exp_id, not exp["is_public"])
    return _back_to(exp_id)


@admin.get("/experiments/{exp_id}/runs.csv")
async def experiment_runs_csv(request: Request, exp_id: int) -> Response:
    exp = await _experiment_or_404(request, exp_id)
    return await runs_csv_response(_store(request), exp, f"experiment-{exp_id}-runs.csv")


# --- La app ---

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
    templates = Jinja2Templates(directory=WEB_DIR / "templates")
    templates.env.globals.update(product_name=settings.product_name, csrf_token=csrf_token,
                                 status_labels=STATUS_LABELS)
    app.state.templates = templates

    app.add_middleware(SessionMiddleware, secret_key=settings.secret_key,
                       https_only=settings.environment == "prod", same_site="lax")
    app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")

    @app.get("/healthz")
    def healthz() -> dict[str, bool]:
        return {"ok": True}

    app.include_router(auth)
    app.include_router(admin)
    return app
