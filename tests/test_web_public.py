"""Las páginas públicas (landing, metodología, privacidad y términos) y la lista de espera (`POST /waitlist`).

Como las demás: httpx con ASGITransport (sin lifespan), el Store real de pruebas (`db`) y `MemoryHits`. Las rutas
GET no tocan la base; las del POST sí.
"""
from __future__ import annotations

import hashlib
import html
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest

from app.config import Settings
from app.queue import MemoryQueue
from app.web.main import create_app
from app.web.security import MemoryHits

SECRET = "waitlist test secret key, long enough"
CONTACT = "contact@example.org"
CONSENT = "I agree to be contacted about this product and accept the privacy notice."
NOTICES = (
    "Measures Claude Haiku 5.5 through the API with web search. It does not measure the Claude apps or other AI "
    "assistants.",
    "AI outputs can be wrong, and they change over time.",
    "These are measured effects, not guarantees. A source with no detectable effect may still matter at a larger "
    "sample size.",
)
LANDING_TEXTS = (
    "Which sources actually move Claude's recommendation?",
    "Dashboards show which pages appear in AI answers. We block them one at a time and measure which ones change "
    "whether Claude recommends you.",
    "For B2B SaaS challengers deciding where to invest PR and review-site budgets.",
    "Founder price: $499 per experiment (list $990)",
    "Program: $1,490",
    "We don't sell placements or content. We measure.",
    CONSENT,
)
PAGES = ("/", "/methodology", "/privacy", "/terms")
# Lo que ninguna página pública dice. Los dos primeros nombres se arman por partes para que no queden escritos en el repo.
FORBIDDEN = ("quitafuentes", "jen" + "ga", "get recommended", "perplexity")
LEGAL_COMMENT = "<!-- revisar con abogado -->"
FILL = "Please accept the privacy notice"


def _app(store=None, **kw):
    args = dict(_env_file=None, product_name="Acme", secret_key=SECRET, contact_email=CONTACT)
    args.update(kw)
    return create_app(Settings(**args), store=store, queue=MemoryQueue(), hits=MemoryHits())


@asynccontextmanager
async def _client(app, ip: str = "198.51.100.9"):
    transport = httpx.ASGITransport(app=app, client=(ip, 4321))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


def _form(**kw) -> dict:
    return {"email": "ana@example.com", "company": "Ana SA", "consent": "yes", "website": "", **kw}


def _ip_hash(ip: str) -> str:
    return hashlib.sha256((SECRET + ip).encode()).hexdigest()


async def _rows(store) -> list[dict]:
    return await store._fetchall("SELECT email, company, consent_text, consent_at, ip_hash FROM waitlist ORDER BY id")


# --- Páginas ---

@pytest.mark.parametrize("path", PAGES)
async def test_public_pages_are_clean_and_titled(path):
    async with _client(_app()) as c:
        r = await c.get(path)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    low = r.text.lower()
    assert not [w for w in FORBIDDEN if w in low]
    assert "<title>" in low and "Acme" in r.text.split("</title>")[0]
    assert '<a class="site-name" href="/">Acme</a>' in r.text
    assert 'href="/methodology"' in r.text and 'href="/privacy"' in r.text and 'href="/terms"' in r.text
    assert "/study" not in r.text  # el estudio llega con la Task 16


async def test_landing_has_the_fixed_texts_and_the_form():
    async with _client(_app()) as c:
        r = await c.get("/")
    for text in LANDING_TEXTS:
        assert text in r.text, text
    assert '<form method="post" action="/waitlist"' in r.text
    assert 'name="email"' in r.text and 'name="company"' in r.text
    assert 'type="checkbox"' in r.text and 'name="consent"' in r.text
    assert "with re-measurements at 30, 60 and 90 days" in r.text
    # El campo trampa: oculto con CSS, sin foco ni autocompletado, y el hueco de los lectores de pantalla.
    hp = r.text[r.text.index('name="website"') - 120:r.text.index('name="website"') + 160]
    assert 'tabindex="-1"' in hp and 'autocomplete="off"' in hp and 'aria-hidden="true"' in r.text
    assert "up to 10 sources" in r.text.lower()


async def test_methodology_follows_the_design():
    async with _client(_app()) as c:
        r = await c.get("/methodology")
    text = html.unescape(r.text)
    for needle in ("B0", "SB", "D2", "D4", "D8", "D16", "P16", "PL:", "SRC:", "Wilson", "Newcombe", "Fisher",
                   "Benjamini-Hochberg", "Cochran-Armitage", "Moves your rate", "Possible effect",
                   "No detectable effect at this sample size", "Claude Haiku 5.5", "about 30 points",
                   "g2.com/categories/crm", "2%", "leak", *NOTICES,
                   "In the public study the analyzed brand is the leader, so the first label reads "
                   "“Moves the leader's rate”."):
        assert needle in text, needle
    assert "fall back" not in text.lower() and "fallback" not in text.lower()  # ningún código lo hace (R58)
    assert "Claude apps" in text  # solo la API, no las apps


@pytest.mark.parametrize("path", ("/privacy", "/terms"))
async def test_legal_pages_name_the_contact_and_end_with_the_lawyer_note(path):
    async with _client(_app()) as c:
        r = await c.get(path)
    assert CONTACT in r.text
    assert r.text.rindex("</section>") < r.text.index(LEGAL_COMMENT) < r.text.index("</main>")  # al final del contenido


async def test_privacy_names_the_law_the_rights_and_the_data():
    async with _client(_app()) as c:
        r = await c.get("/privacy")
    text = html.unescape(r.text)
    for needle in ("André Butrón, Mexico", "LFPDPPP", "Ley Federal de Protección de Datos Personales en Posesión "
                   "de los Particulares", "access", "rectification", "cancellation", "opposition", "ARCO",
                   "email", "company", "date of consent", "hashed IP address", "12 months"):
        assert needle in text, needle


async def test_privacy_does_not_promise_the_hash_is_irreversible():
    async with _client(_app()) as c:
        r = await c.get("/privacy")
    text = html.unescape(r.text).lower()
    for claim in ("cannot recover", "one-way", "irreversible"):
        assert claim not in text, claim
    assert "we do not store the address itself" in text


def test_the_web_container_does_not_write_an_access_log():
    """El aviso dice que la IP solo se guarda con hash; el log de acceso de uvicorn la escribiría en claro."""
    dockerfile = (Path(__file__).resolve().parent.parent / "Dockerfile").read_text()
    (cmd,) = [line for line in dockerfile.splitlines() if line.startswith("CMD ")]
    assert '"uvicorn"' in cmd and '"--no-access-log"' in cmd


async def test_terms_carry_the_notices_and_no_payments():
    async with _client(_app()) as c:
        r = await c.get("/terms")
    text = html.unescape(r.text)
    for n in NOTICES:
        assert n in text
    assert "No payments are taken" in text and "placements or content" in text


async def test_contact_email_missing_in_dev_is_flagged():
    async with _client(_app(contact_email="")) as c:
        r = await c.get("/privacy")
    assert r.status_code == 200 and "(contact email not configured)" in r.text


# --- Lista de espera ---

@pytest.mark.db
async def test_waitlist_stores_the_signup(store):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(email="  Ana@Example.com ", company="  Ana SA  "))
    assert r.status_code == 200 and "on the list" in r.text
    (row,) = await _rows(store)
    assert (row["email"], row["company"], row["consent_text"]) == ("ana@example.com", "Ana SA", CONSENT)
    assert row["ip_hash"] == _ip_hash("198.51.100.9") and row["consent_at"] is not None
    assert "198.51.100.9" not in str(row)


@pytest.mark.db
async def test_waitlist_company_is_optional(store):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(company="   "))
    assert r.status_code == 200
    assert (await _rows(store))[0]["company"] is None


@pytest.mark.db
async def test_waitlist_without_consent_is_400_and_keeps_the_values(store):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(consent="", company="<b>Ana</b> & Co"))
        assert r.status_code == 400 and FILL in r.text
        assert 'value="ana@example.com"' in r.text
        assert "<b>Ana</b>" not in r.text and "&lt;b&gt;Ana&lt;/b&gt;" in r.text  # escapado
        assert "checked" not in r.text.split('name="consent"')[1].split(">")[0]  # la casilla no se marca sola
        data = _form()
        del data["consent"]  # sin el campo, como un navegador con la casilla sin marcar
        r = await c.post("/waitlist", data=data)
        assert r.status_code == 400 and FILL in r.text
    assert await _rows(store) == []


@pytest.mark.db
@pytest.mark.parametrize("email", ("", "no-at-sign", "a@b", "a b@c.com", "a@@b.com", "x" * 250 + "@b.com"))
async def test_waitlist_rejects_a_bad_email(store, email):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(email=email))
    assert r.status_code == 400 and "Please enter a valid email address." in r.text
    assert await _rows(store) == []


@pytest.mark.db
async def test_waitlist_rejects_a_long_company(store):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(company="c" * 121))
        ok = await c.post("/waitlist", data=_form(company="c" * 120))
    assert r.status_code == 400 and "at most 120 characters" in r.text
    assert ok.status_code == 200 and len(await _rows(store)) == 1


@pytest.mark.db
async def test_waitlist_honeypot_answers_200_and_saves_nothing(store):
    async with _client(_app(store)) as c:
        trap = await c.post("/waitlist", data=_form(website="http://spam.example"))
        real = await c.post("/waitlist", data=_form(email="real@example.com"))
    assert trap.status_code == 200 and trap.text == real.text
    assert [r["email"] for r in await _rows(store)] == ["real@example.com"]


@pytest.mark.db
async def test_waitlist_honeypot_wins_over_the_other_checks(store):
    async with _client(_app(store)) as c:
        r = await c.post("/waitlist", data=_form(website="x", consent="", email="nope"))
    assert r.status_code == 200 and await _rows(store) == []


@pytest.mark.db
async def test_waitlist_sixth_post_from_one_ip_is_429(store):
    async with _client(_app(store)) as c:
        for i in range(5):
            r = await c.post("/waitlist", data=_form(email=f"u{i}@example.com"))
            assert r.status_code == 200
        r = await c.post("/waitlist", data=_form(email="u6@example.com"))
        assert r.status_code == 429 and r.headers["Retry-After"] == "3600" and "Too many attempts" in r.text
        assert len(await _rows(store)) == 5
    async with _client(_app(store)) as other:  # otro contador: es otra app, y otra IP
        r = await other.post("/waitlist", data=_form(email="u7@example.com"))
        assert r.status_code == 200


@pytest.mark.db
async def test_waitlist_limit_counts_every_post_and_is_per_ip(store):
    app = _app(store)
    async with _client(app) as c:
        for _ in range(5):  # los intentos fallidos también cuentan
            assert (await c.post("/waitlist", data=_form(consent=""))).status_code == 400
        assert (await c.post("/waitlist", data=_form())).status_code == 429
    async with _client(app, ip="203.0.113.7") as other:
        assert (await other.post("/waitlist", data=_form())).status_code == 200
    assert [r["ip_hash"] for r in await _rows(store)] == [_ip_hash("203.0.113.7")]


@pytest.mark.db
async def test_waitlist_duplicate_email_answers_the_same_page(store):
    async with _client(_app(store)) as c:
        first = await c.post("/waitlist", data=_form())
        again = await c.post("/waitlist", data=_form(email="ANA@example.com", company="Other"))
    assert first.status_code == again.status_code == 200 and first.text == again.text
    assert len(await _rows(store)) == 1


async def test_waitlist_needs_no_session_or_csrf():
    """Es un formulario público: sin cookie ni token (R54). Con el límite agotado ni siquiera toca la base."""
    app = _app()
    async with _client(app) as c:
        r = await c.post("/waitlist", data=_form(website="x"))  # el campo trampa responde sin abrir la base
    assert r.status_code == 200 and "csrf" not in r.text.lower()
    assert "set-cookie" not in r.headers


async def test_thank_you_page_is_clean():
    async with _client(_app()) as c:
        r = await c.post("/waitlist", data=_form(website="x"))
    low = r.text.lower()
    assert not [w for w in FORBIDDEN if w in low]
    assert "<title>" in low and "Acme" in r.text.split("</title>")[0]
