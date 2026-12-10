"""Ayudantes que comparten los routers de la web (el admin y los que vengan: reporte, páginas públicas, estudio).

Lo que `create_app` deja en `app.state` (configuración, Store, cola, contador de intentos y plantillas) se lee
de la petición, así que un router no importa la app ni otro router.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from fastapi import Request
from fastapi.responses import RedirectResponse, Response

from app.config import Settings
from app.queue import Queue
from app.report import runs_csv
from app.store import Store
from app.web.security import Hits


def settings_of(request: Request) -> Settings:
    return request.app.state.settings


def store_of(request: Request) -> Store:
    return request.app.state.store


def queue_of(request: Request) -> Queue:
    return request.app.state.queue


def hits_of(request: Request) -> Hits:
    return request.app.state.hits


def render(request: Request, name: str, context: dict[str, Any] | None = None, *,
           status_code: int = 200, headers: Mapping[str, str] | None = None) -> Response:
    return request.app.state.templates.TemplateResponse(request, name, context or {}, status_code=status_code,
                                                        headers=headers)


def see_other(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


async def runs_csv_response(store: Store, exp: dict, filename: str) -> Response:
    """El CSV de corridas (`app.report.runs_csv`) como descarga. Lo sirven el admin y el enlace del cliente."""
    return Response(runs_csv(exp, await store.runs(exp["id"])), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})
