"""El sitio público: landing, metodología, privacidad, términos y la lista de espera (`POST /waitlist`).

Sin cuentas ni sesión: el formulario no lleva token CSRF (R54), y lo protegen un campo trampa y un límite de
intentos por IP. De la IP solo se guarda `sha256(SECRET_KEY + ip)`; no es irreversible para quien tenga la clave
(el IPv4 tiene solo 2^32 valores), así que el aviso la llama "hash" y nunca "irrecuperable". El contenedor web
arranca con `--no-access-log` para que uvicorn no escriba la IP en claro en sus logs.
"""
from __future__ import annotations

import hashlib
import re
from typing import Annotated, Any

from fastapi import APIRouter, Form, Request
from fastapi.responses import Response

from app.report import LABEL_MOVES, LABEL_NONE, LABEL_POSSIBLE
from app.web.common import hits_of, render, settings_of, store_of
from app.web.security import client_ip

public_router = APIRouter()

CONSENT_TEXT = "I agree to be contacted about this product and accept the privacy notice."
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
EMAIL_MAX = 254
COMPANY_MAX = 120
WAITLIST_LIMIT = 5  # intentos por IP y ventana; cada POST cuenta, sea bueno o no
WAITLIST_WINDOW_S = 3600


def _context(request: Request, **extra: Any) -> dict[str, Any]:
    """Lo que comparten las páginas: el correo de contacto (vacío si no está configurado) y el texto del consentimiento."""
    return {"contact_email": settings_of(request).contact_email.strip(), "consent_text": CONSENT_TEXT, **extra}


def _page(request: Request, name: str, **extra: Any) -> Response:
    return render(request, name, _context(request, **extra))


@public_router.get("/")
async def landing(request: Request) -> Response:
    return _page(request, "landing.html", email="", company="", error=None)


@public_router.get("/methodology")
async def methodology(request: Request) -> Response:
    return _page(request, "methodology.html", labels=(LABEL_MOVES, LABEL_POSSIBLE, LABEL_NONE))


@public_router.get("/privacy")
async def privacy(request: Request) -> Response:
    return _page(request, "privacy.html")


@public_router.get("/terms")
async def terms(request: Request) -> Response:
    return _page(request, "terms.html")


def _invalid(request: Request, message: str, email: str, company: str) -> Response:
    """La landing otra vez, con el mensaje y lo que escribió la persona (la plantilla lo escapa)."""
    return render(request, "landing.html", _context(request, email=email, company=company, error=message),
                  status_code=400)


@public_router.post("/waitlist")
async def join_waitlist(request: Request, email: Annotated[str, Form()] = "", company: Annotated[str, Form()] = "",
                        consent: Annotated[str, Form()] = "", website: Annotated[str, Form()] = "") -> Response:
    """Orden fijo: el límite (todo POST cuenta), la trampa, el consentimiento, el correo y la empresa.

    Un correo repetido recibe la misma página de gracias que uno nuevo: no se revela quién ya está inscrito.
    """
    settings = settings_of(request)
    ip_hash = hashlib.sha256((settings.secret_key + client_ip(request)).encode()).hexdigest()
    if not await hits_of(request).hit(f"waitlist:{ip_hash}", WAITLIST_LIMIT, WAITLIST_WINDOW_S):
        return render(request, "error.html", {"status_code": 429, "message": "Too many attempts. Try again later."},
                      status_code=429, headers={"Retry-After": str(WAITLIST_WINDOW_S)})
    if website.strip():  # solo un programa llena el campo oculto: se le responde como si hubiera funcionado
        return render(request, "waitlist_done.html")
    email, company = email.strip(), company.strip()
    if not consent.strip():
        return _invalid(request, "Please accept the privacy notice", email, company)
    if len(email) > EMAIL_MAX or not EMAIL.fullmatch(email):
        return _invalid(request, "Please enter a valid email address.", email, company)
    if len(company) > COMPANY_MAX:
        return _invalid(request, f"Company must be at most {COMPANY_MAX} characters.", email, company)
    await store_of(request).add_waitlist(email=email, company=company or None, consent_text=CONSENT_TEXT,
                                         ip_hash=ip_hash)
    return render(request, "waitlist_done.html")
