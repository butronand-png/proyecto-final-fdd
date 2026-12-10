"""Seguridad de la web: sesión de admin, CSRF y el contador de intentos por IP.

La sesión es la cookie firmada de Starlette (`SessionMiddleware`). Guarda la marca de admin y un token
CSRF por sesión, que cada formulario manda en el campo oculto `csrf`.
"""
from __future__ import annotations

import secrets
import time
from collections.abc import Callable
from typing import Protocol

from fastapi import HTTPException, Request, status

LOGIN_PATH = "/admin/login"
_ADMIN = "admin"
_CSRF = "csrf"


def is_admin(request: Request) -> bool:
    return request.session.get(_ADMIN) is True


def require_admin(request: Request) -> None:
    """Dependencia de las rutas del admin: sin sesión de admin, 303 a /admin/login.

    A una petición de htmx se le responde 401 con `HX-Redirect`: htmx sigue los 303 por su cuenta y pegaría
    la página de acceso dentro del fragmento.
    """
    if is_admin(request):
        return
    if request.headers.get("HX-Request") == "true":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, headers={"HX-Redirect": LOGIN_PATH})
    raise HTTPException(status.HTTP_303_SEE_OTHER, headers={"Location": LOGIN_PATH})


def csrf_token(request: Request) -> str:
    """El token CSRF de la sesión; lo crea la primera vez que una página lo pide."""
    token = request.session.get(_CSRF)
    if not isinstance(token, str) or not token:
        token = secrets.token_urlsafe(32)
        request.session[_CSRF] = token
    return token


def verify_csrf(request: Request, token: str | None) -> None:
    """403 si el token falta o no es el de la sesión."""
    expected = request.session.get(_CSRF)
    if not (isinstance(expected, str) and expected and token
            and secrets.compare_digest(token.encode("utf-8"), expected.encode("utf-8"))):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Invalid or missing CSRF token. Reload the page and try again.")


def check_password(given: str, expected: str | None) -> bool:
    """Compara en tiempo constante. Sin ADMIN_PASSWORD nadie entra: compare_digest("", "") daría True."""
    if not expected:
        return False
    return secrets.compare_digest(given.encode("utf-8"), expected.encode("utf-8"))


def start_admin_session(request: Request) -> None:
    """Rota la sesión al entrar: la borra y la crea con la marca de admin y un token CSRF nuevo."""
    request.session.clear()
    request.session[_ADMIN] = True
    request.session[_CSRF] = secrets.token_urlsafe(32)


def end_session(request: Request) -> None:
    request.session.clear()


def client_ip(request: Request) -> str:
    """La IP del cliente según uvicorn, que solo toma X-Forwarded-For de los proxies en los que confía."""
    return request.client.host if request.client else "unknown"


class Hits(Protocol):
    async def hit(self, key: str, limit: int, window_s: int) -> bool:
        """Cuenta un intento. False si con él `key` pasa de `limit` intentos en la ventana."""
        ...


class MemoryHits:
    """Contador en memoria, para pruebas. La ventana dura `window_s` desde el primer intento, como en RedisHits."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._windows: dict[str, tuple[float, int]] = {}  # llave -> (inicio de la ventana, intentos)

    async def hit(self, key: str, limit: int, window_s: int) -> bool:
        now = self._clock()
        start, count = self._windows.get(key, (now, 0))
        if now - start >= window_s:
            start, count = now, 0
        self._windows[key] = (start, count + 1)
        return count + 1 <= limit


class RedisHits:
    """Contador en Redis: INCR de `hits:{key}`; el primer intento abre la ventana con EXPIRE NX.

    Con NX, si el proceso cae entre los dos comandos, el siguiente intento pone la expiración que faltó.
    """

    def __init__(self, redis) -> None:
        self._redis = redis

    async def hit(self, key: str, limit: int, window_s: int) -> bool:
        k = f"hits:{key}"
        n = await self._redis.incr(k)
        await self._redis.expire(k, window_s, nx=True)
        return n <= limit
