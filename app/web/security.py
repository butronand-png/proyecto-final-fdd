"""Seguridad de la web: sesión de admin, CSRF, el contador de intentos por IP y `Cache-Control` del admin.

La sesión es la cookie firmada de Starlette (`SessionMiddleware`). Guarda la marca de admin, una marca de la
contraseña con la que se entró y un token CSRF por sesión, que cada formulario manda en el campo oculto `csrf`.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from collections.abc import Callable
from typing import Protocol

from fastapi import HTTPException, Request, status
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

LOGIN_PATH = "/admin/login"
_ADMIN = "admin"
_PASSWORD_TAG = "pw"
_CSRF = "csrf"


def _password_tag(request: Request) -> str:
    """HMAC-SHA256(SECRET_KEY, ADMIN_PASSWORD), 16 caracteres hex: cambia si cambia la contraseña."""
    settings = request.app.state.settings
    return hmac.new(settings.secret_key.encode("utf-8"), (settings.admin_password or "").encode("utf-8"),
                    hashlib.sha256).hexdigest()[:16]


def is_admin(request: Request) -> bool:
    """Sesión de admin abierta con la ADMIN_PASSWORD de ahora: cambiarla cierra toda sesión, aun las copiadas."""
    tag = request.session.get(_PASSWORD_TAG)
    return (request.session.get(_ADMIN) is True and bool(request.app.state.settings.admin_password)
            and isinstance(tag, str)
            and secrets.compare_digest(tag.encode("utf-8"), _password_tag(request).encode("utf-8")))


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
    """Rota la sesión al entrar: la borra y la crea con la marca de admin, la de la contraseña y un token CSRF
    nuevo."""
    request.session.clear()
    request.session[_ADMIN] = True
    request.session[_PASSWORD_TAG] = _password_tag(request)
    request.session[_CSRF] = secrets.token_urlsafe(32)


def end_session(request: Request) -> None:
    request.session.clear()


class NoStoreAdmin:
    """Middleware ASGI: toda respuesta bajo /admin, la de acceso incluida, lleva `Cache-Control: no-store` (P3).

    Las páginas del admin traen enlaces secretos de reportes, preguntas de clientes y el token CSRF: sin esto, el
    botón de atrás o la caché de una máquina compartida las muestran después de cerrar la sesión. Un 500 lo arma
    `ServerErrorMiddleware`, que va por fuera de este middleware; su página no trae datos.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        path = scope.get("path", "") if scope["type"] == "http" else ""
        if path != "/admin" and not path.startswith("/admin/"):
            await self.app(scope, receive, send)
            return

        async def send_no_store(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message)["Cache-Control"] = "no-store"
            await send(message)

        await self.app(scope, receive, send_no_store)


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

    Los dos comandos van en una transacción (MULTI/EXEC): una caída entre ellos no deja una llave sin
    expiración, y las llaves de un solo uso (`create:{form_id}`) no tendrían otro intento que la pusiera.
    """

    def __init__(self, redis) -> None:
        self._redis = redis

    async def hit(self, key: str, limit: int, window_s: int) -> bool:
        k = f"hits:{key}"
        async with self._redis.pipeline(transaction=True) as pipe:
            n, _ = await pipe.incr(k).expire(k, window_s, nx=True).execute()
        return n <= limit
