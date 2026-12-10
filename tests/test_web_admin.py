"""Admin web: acceso, CSRF, formulario con estimación, progreso, reanudar, cancelar, publicar y CSV.

Las pruebas usan httpx con ASGITransport (no corre el lifespan: todo va inyectado), el Store real de pruebas,
`MemoryQueue` y `MemoryHits`. Ninguna toca la API de Anthropic ni Redis.
"""
from __future__ import annotations

import asyncio
import csv
import html
import io
import json
import re
from contextlib import asynccontextmanager

import httpx
import pytest

import app.web.main as web_main
from app.arms import ArmSpec, baseline_arms
from app.config import Settings
from app.engine import RunResult
from app.pricing import Usage, estimate_experiment_cost, estimate_experiment_runs
from app.web.main import ArqQueue, MemoryQueue, create_app
from app.web.security import MemoryHits, RedisHits, check_password

PW = "correct horse battery staple"
Q = "What's the best CRM for a small marketing agency?"
FIELDS = ("query", "brand", "aliases", "competitors", "sources")
CSV_HEADER = "key,arm,kind,idx,status,recommended,n_results,leak,searches,stop_reason,cost_usd"
CANCEL_NOTE = ("If the worker is running this experiment, stop it first (docker compose stop worker); "
               "otherwise it keeps going until its current phase ends.")
DUPLICATE_NOTICE = "That form was already submitted, so no second experiment was created."
DEMO = {"query": Q, "brand": "Monday", "brand_aliases": ["monday.com", "Monday CRM"],
        "competitors": ["HubSpot|HubSpot CRM", "Salesforce"], "sources": ["g2.com", "capterra.com"]}


def _settings(tmp_path, **kw) -> Settings:
    # replay_path en tmp_path: las pruebas nunca ven el demo.json real de data/replay/.
    args = dict(_env_file=None, admin_password=PW, product_name="Acme", engine_model="mdl", search_tool_version="tv",
                replay_path=str(tmp_path / "demo.jsonl"))
    args.update(kw)
    return Settings(**args)


def _app(store, tmp_path, *, queue=None, hits=None, **kw):
    return create_app(_settings(tmp_path, **kw), store=store, queue=queue if queue is not None else MemoryQueue(),
                      hits=hits if hits is not None else MemoryHits())


@asynccontextmanager
async def _client(app, ip: str = "127.0.0.1"):
    transport = httpx.ASGITransport(app=app, client=(ip, 1234))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


async def csrf(client: httpx.AsyncClient, path: str) -> str:
    """El token del campo oculto `csrf` de la página."""
    r = await client.get(path)
    assert r.status_code == 200, r.text
    m = re.search(r'name="csrf" value="([^"]+)"', r.text)
    assert m, f"no csrf field in {path}"
    return m.group(1)


async def login(client: httpx.AsyncClient, password: str = PW) -> None:
    r = await client.post("/admin/login", data={"password": password, "csrf": await csrf(client, "/admin/login")})
    assert (r.status_code, r.headers.get("location")) == (303, "/admin"), r.text


def _field(page: str, name: str) -> str:
    """Lo que trae un campo del formulario: el texto de su <textarea> o el value de su <input>."""
    m = (re.search(rf'<textarea[^>]*\bname="{name}"[^>]*>(.*?)</textarea>', page, re.S)
         or re.search(rf'<input[^>]*\bname="{name}"[^>]*\bvalue="([^"]*)"', page))
    assert m, f"no field {name}"
    return html.unescape(m.group(1))


def _form(token: str, **over) -> dict:
    data = {"csrf": token, "query": Q, "brand": "Monday", "aliases": "monday.com, Monday CRM",
            "competitors": "HubSpot|HubSpot CRM\nSalesforce", "sources": "g2.com\ncapterra.com"}
    data.update(over)
    return data


async def new_form(client: httpx.AsyncClient, **over) -> dict:
    """`_form` con el token CSRF y el form_id de un formulario recién abierto en /admin/new, como el navegador."""
    r = await client.get("/admin/new")
    assert r.status_code == 200, r.text
    return _form(_field(r.text, "csrf"), form_id=_field(r.text, "form_id"), **over)


def _created_id(r: httpx.Response) -> int:
    assert r.status_code == 303, r.text
    return int(r.headers["location"].removeprefix("/admin/experiments/"))


async def _experiment(store, *, status: str = "queued", engine_mode: str = "replay", **kw) -> int:
    args = dict(query=Q, brand="Monday", brand_aliases=["monday.com"], competitors=["HubSpot"], sources=["g2.com"],
                engine_mode=engine_mode, model="mdl", tool_version="tv", est_cost_usd=4.0)
    args.update(kw)
    eid, _ = await store.create_experiment(**args)
    if status != "queued":
        await store.set_status(eid, status)
    return eid


def _result(*urls: str, cost: float = 0.01) -> RunResult:
    return RunResult(text="t", results=[{"url": u, "domain": "g2.com"} for u in urls], cited=[], usage=Usage(10, 5, 1),
                     cost_usd=cost, stop_reason="end_turn")


# --- acceso ---

@pytest.mark.db
async def test_admin_requires_login(store, tmp_path):
    eid = await _experiment(store)
    async with _client(_app(store, tmp_path)) as c:
        r = await c.get("/admin")
        assert (r.status_code, r.headers["location"]) == (303, "/admin/login")
        for path in ("/admin/new", f"/admin/experiments/{eid}", f"/admin/experiments/{eid}/progress",
                     f"/admin/experiments/{eid}/runs.csv"):
            r = await c.get(path)
            assert (r.status_code, r.headers["location"]) == (303, "/admin/login"), path
        token = await csrf(c, "/admin/login")  # con un token válido, pero sin sesión de admin
        for path in ("/admin/estimate", "/admin/experiments", f"/admin/experiments/{eid}/resume",
                     f"/admin/experiments/{eid}/cancel", f"/admin/experiments/{eid}/publish"):
            r = await c.post(path, data=_form(token))
            assert (r.status_code, r.headers["location"]) == (303, "/admin/login"), path
        # htmx seguiría el 303 por su cuenta y pegaría la página de acceso en el fragmento.
        r = await c.get(f"/admin/experiments/{eid}/progress", headers={"HX-Request": "true"})
        assert (r.status_code, r.headers["hx-redirect"]) == (401, "/admin/login")
    assert [(e["id"], e["status"], e["is_public"]) for e in await store.list_experiments()] == [(eid, "queued", False)]


@pytest.mark.db
async def test_login_wrong_password_401_and_rate_limited(store, tmp_path):
    app = _app(store, tmp_path)
    async with _client(app) as c:
        token = await csrf(c, "/admin/login")
        for _ in range(10):
            r = await c.post("/admin/login", data={"password": "wrong", "csrf": token})
            assert r.status_code == 401 and "Wrong password." in r.text
        r = await c.post("/admin/login", data={"password": PW, "csrf": token})
        assert r.status_code == 429 and "Too many attempts" in r.text  # el intento 11 del minuto, aunque sea el bueno
        assert (await c.get("/admin")).status_code == 303
    async with _client(app, ip="203.0.113.7") as other:  # otra IP lleva su propia cuenta
        await login(other)
        assert (await other.get("/admin")).status_code == 200


@pytest.mark.db
async def test_login_rotates_the_session_and_logout_ends_it(store, tmp_path):
    async with _client(_app(store, tmp_path)) as c:
        before = await csrf(c, "/admin/login")
        await login(c)
        page = await c.get("/admin")
        assert page.status_code == 200 and "<title>Experiments · Acme</title>" in page.text
        assert (await c.get("/admin/login")).headers["location"] == "/admin"  # ya hay sesión
        after = await csrf(c, "/admin")
        assert after != before
        assert (await c.post("/admin/logout", data={"csrf": before})).status_code == 403  # el token de antes ya no vale
        r = await c.post("/admin/logout", data={"csrf": after})
        assert (r.status_code, r.headers["location"]) == (303, "/admin/login")
        assert (await c.get("/admin")).status_code == 303


@pytest.mark.db
@pytest.mark.parametrize("password", [None, ""])
async def test_login_is_closed_without_an_admin_password(store, tmp_path, password):
    async with _client(_app(store, tmp_path, admin_password=password)) as c:
        assert "ADMIN_PASSWORD" in (await c.get("/admin/login")).text
        token = await csrf(c, "/admin/login")
        for given in ("", "anything"):  # compare_digest("", "") daría True: un formulario vacío entraría
            assert (await c.post("/admin/login", data={"password": given, "csrf": token})).status_code == 401
        assert (await c.get("/admin")).status_code == 303


@pytest.mark.db
async def test_post_without_csrf_is_403(store, tmp_path):
    queue = MemoryQueue()
    eid = await _experiment(store, status="paused_budget")
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        no_token = {k: v for k, v in _form("x").items() if k != "csrf"}
        for path in ("/admin/estimate", "/admin/experiments", f"/admin/experiments/{eid}/resume",
                     f"/admin/experiments/{eid}/cancel", f"/admin/experiments/{eid}/publish", "/admin/logout"):
            for data in (no_token, {**no_token, "csrf": ""}, {**no_token, "csrf": "not-the-token"}):
                assert (await c.post(path, data=data)).status_code == 403, (path, data.get("csrf"))
        assert (await c.get("/admin")).status_code == 200  # el logout sin token no cerró la sesión
    async with _client(_app(store, tmp_path)) as fresh:
        assert (await fresh.post("/admin/login", data={"password": PW})).status_code == 403  # ni sesión ni token
        await csrf(fresh, "/admin/login")
        assert (await fresh.post("/admin/login", data={"password": PW, "csrf": "nope"})).status_code == 403
        assert (await fresh.get("/admin")).status_code == 303
    e = await store.get_experiment(eid)
    assert (e["status"], e["is_public"]) == ("paused_budget", False) and queue.ids == []
    assert [x["id"] for x in await store.list_experiments()] == [eid]


def test_check_password():
    assert check_password(PW, PW) is True
    assert check_password("contraseña", "contraseña") is True  # no ASCII: compare_digest sobre bytes
    assert check_password("wrong", PW) is False
    assert check_password("", "") is False and check_password("", None) is False


async def test_memory_hits_counts_per_key_in_a_window_that_starts_at_the_first_hit():
    now = [1000.0]
    hits = MemoryHits(clock=lambda: now[0])
    assert [await hits.hit("a", 2, 60) for _ in range(3)] == [True, True, False]
    assert await hits.hit("b", 2, 60) is True
    now[0] += 59.9
    assert await hits.hit("a", 2, 60) is False
    now[0] += 0.1
    assert await hits.hit("a", 2, 60) is True  # 60 s después del primer intento empieza otra ventana


async def test_redis_hits_counts_with_incr_and_sets_the_window_with_expire_nx():
    class FakeRedis:
        def __init__(self):
            self.calls, self.counts = [], {}

        async def incr(self, k):
            self.calls.append(("incr", k))
            self.counts[k] = self.counts.get(k, 0) + 1
            return self.counts[k]

        async def expire(self, k, seconds, nx=False):
            self.calls.append(("expire", k, seconds, nx))
            return True

    redis = FakeRedis()
    hits = RedisHits(redis)
    assert [await hits.hit("login:203.0.113.7", 2, 60) for _ in range(3)] == [True, True, False]
    assert redis.calls[:2] == [("incr", "hits:login:203.0.113.7"), ("expire", "hits:login:203.0.113.7", 60, True)]


@pytest.mark.parametrize("environment, secure", [("dev", False), ("prod", True)])
async def test_session_cookie_is_httponly_lax_and_secure_in_prod(tmp_path, environment, secure):
    app = create_app(_settings(tmp_path, environment=environment, secret_key="k" * 40), queue=MemoryQueue())
    async with _client(app) as c:
        cookie = (await c.get("/admin/login")).headers["set-cookie"]
    attrs = [a.strip().lower() for a in cookie.split(";")[1:]]
    assert "httponly" in attrs and "samesite=lax" in attrs and ("secure" in attrs) is secure


# --- la app y sus conexiones ---

async def test_arq_queue_enqueues_the_worker_job_with_its_id():
    class Pool:
        def __init__(self):
            self.calls = []

        async def enqueue_job(self, *args, **kwargs):
            self.calls.append((args, kwargs))

    pool = Pool()
    await ArqQueue(pool).enqueue_experiment(7)
    assert pool.calls == [(("experiment_job", 7), {"_job_id": "exp-7"})]


async def test_lifespan_opens_nothing_when_store_and_queue_are_injected(tmp_path, monkeypatch):
    def boom(*args, **kwargs):
        raise AssertionError("nothing may be opened")

    monkeypatch.setattr(web_main, "create_pool", boom)
    monkeypatch.setattr(web_main.Store, "open", boom)
    store, queue = object(), MemoryQueue()
    app = create_app(_settings(tmp_path), store=store, queue=queue)
    async with app.router.lifespan_context(app):
        assert app.state.store is store and app.state.queue is queue
        assert isinstance(app.state.hits, MemoryHits)  # sin pool de Redis propio, el contador va en memoria


async def test_lifespan_opens_and_closes_what_is_not_injected(tmp_path, monkeypatch):
    events = []

    class FakeStore:
        async def apply_schema(self):
            events.append("schema")

        async def close(self):
            events.append("store closed")

    class FakePool:
        async def aclose(self):
            events.append("pool closed")

    async def open_store(dsn):
        events.append(("store", dsn))
        return FakeStore()

    async def fake_create_pool(redis_settings):
        events.append(("pool", redis_settings.host))
        return FakePool()

    monkeypatch.setattr(web_main.Store, "open", open_store)
    monkeypatch.setattr(web_main, "create_pool", fake_create_pool)
    app = create_app(_settings(tmp_path, database_url="postgresql://u:p@dbhost:5432/x",
                               redis_url="redis://redishost:6379/0"))
    async with app.router.lifespan_context(app):
        assert isinstance(app.state.store, FakeStore)
        assert isinstance(app.state.queue, ArqQueue) and isinstance(app.state.hits, RedisHits)
    assert events == [("store", "postgresql://u:p@dbhost:5432/x"), "schema", ("pool", "redishost"), "pool closed",
                      "store closed"]


# --- lista, formulario y estimación ---

@pytest.mark.db
async def test_list_shows_experiments_newest_first_and_escapes_them(store, tmp_path):
    first = await _experiment(store, query="<script>alert(1)</script> best crm?")
    second = await _experiment(store, brand=None, sources=[], status="done")
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        page = (await c.get("/admin")).text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page and "<script>alert(1)" not in page
    assert page.index(f'href="/admin/experiments/{second}"') < page.index(f'href="/admin/experiments/{first}"')


@pytest.mark.db
async def test_pages_use_the_vendored_htmx_and_nothing_external(store, tmp_path):
    eid = await _experiment(store)
    async with _client(_app(store, tmp_path)) as c:
        login_page = (await c.get("/admin/login")).text
        await login(c)
        pages = [login_page] + [(await c.get(p)).text for p in ("/admin", "/admin/new", f"/admin/experiments/{eid}")]
        htmx = await c.get("/static/vendor/htmx.min.js")
        css = await c.get("/static/style.css")
    assert htmx.status_code == 200 and 'version:"2.' in htmx.text and css.status_code == 200
    for page in pages:
        assert re.search(r'(src|href|action)="(https?:)?//', page) is None  # sin CDN: la demo corre sin internet
        assert "quitafuentes" not in page.lower()
    assert all('src="/static/vendor/htmx.min.js"' in p for p in pages[2:])


@pytest.mark.db
async def test_create_experiment_enqueues(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        r = await c.post("/admin/experiments", data=await new_form(c))
        exp_id = _created_id(r)
        assert r.headers["location"] == f"/admin/experiments/{exp_id}"
        page = await c.get(r.headers["location"])
    assert queue.ids == [exp_id]
    e = await store.get_experiment(exp_id)
    assert e["sources"] == ["g2.com", "capterra.com"]
    assert (e["query"], e["brand"], e["brand_aliases"], e["competitors"]) == (
        Q, "Monday", ["monday.com", "Monday CRM"], ["HubSpot|HubSpot CRM", "Salesforce"])
    assert (e["engine_mode"], e["model"], e["tool_version"], e["status"]) == ("replay", "mdl", "tv", "queued")
    assert e["est_cost_usd"] == pytest.approx(estimate_experiment_cost(2), abs=1e-4)
    assert page.status_code == 200 and f"<title>Experiment {exp_id} · Acme</title>" in page.text
    assert Q in html.unescape(page.text) and "Monday" in page.text


@pytest.mark.db
async def test_create_in_study_mode_keeps_brand_and_sources_empty(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        r = await c.post("/admin/experiments",
                         data=await new_form(c, brand=" ", aliases="", competitors="", sources=""))
    e = await store.get_experiment(_created_id(r))
    assert (e["brand"], e["sources"], e["brand_aliases"]) == (None, [], [])
    assert e["est_cost_usd"] == pytest.approx(estimate_experiment_cost(0), abs=1e-4) and queue.ids == [e["id"]]


@pytest.mark.db
async def test_a_double_submit_creates_one_experiment(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        data = await new_form(c)
        # Doble clic: dos POST iguales a la vez, con el mismo token CSRF (es de la sesión) y el mismo form_id.
        pair = await asyncio.gather(*(c.post("/admin/experiments", data=data) for _ in range(2)))
        again = await c.post("/admin/experiments", data=data)  # Atrás y otra vez "Launch experiment"
        [exp] = await store.list_experiments()
        assert [r.status_code for r in (*pair, again)] == [303] * 3
        assert sorted(r.headers["location"] for r in (*pair, again)) == sorted(
            [f"/admin/experiments/{exp['id']}", "/admin?duplicate=1", "/admin?duplicate=1"])
        listed = (await c.get("/admin?duplicate=1")).text
        assert DUPLICATE_NOTICE in listed and f'href="/admin/experiments/{exp["id"]}"' in listed
        assert DUPLICATE_NOTICE not in (await c.get("/admin")).text
        other = _created_id(await c.post("/admin/experiments", data=await new_form(c)))  # otro formulario sí lanza
    assert queue.ids == [exp["id"], other]


@pytest.mark.db
async def test_each_form_has_its_own_form_id_and_a_rejected_post_leaves_it_unused(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        data = await new_form(c)
        assert data["form_id"] and data["form_id"] != (await new_form(c))["form_id"]
        rejected = await c.post("/admin/experiments", data={**data, "query": ""})
        assert rejected.status_code == 400 and _field(rejected.text, "form_id") not in ("", data["form_id"])
        exp_id = _created_id(await c.post("/admin/experiments", data=data))  # el 400 no gastó el form_id
    assert queue.ids == [exp_id]


@pytest.mark.db
async def test_create_without_a_form_id_is_400(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        data = await new_form(c)
        for missing in ({k: v for k, v in data.items() if k != "form_id"}, {**data, "form_id": ""}):
            r = await c.post("/admin/experiments", data=missing)
            assert r.status_code == 400 and "The form is out of date. Check the inputs and launch again." in r.text
            assert _field(r.text, "form_id") and _field(r.text, "query") == Q  # vuelve con un form_id nuevo
    assert await store.list_experiments() == [] and queue.ids == []


@pytest.mark.db
@pytest.mark.parametrize("over, message", [
    ({"sources": "g2.com\nhttps://www.g2.com/"}, "Duplicate source: g2.com"),
    ({"sources": "\n".join(f"site{i}.com" for i in range(11))}, "Too many sources: the limit is 10, got 11."),
    ({"query": ""}, "The question must be between 5 and 300 characters."),
    ({"query": "x" * 301}, "The question must be between 5 and 300 characters."),
    ({"brand": "b" * 81}, "The brand must be at most 80 characters."),
    ({"brand": "", "sources": "g2.com"}, "Sources need a brand"),
    ({"sources": "g2.com, not a domain"}, "Invalid source"),
])
async def test_create_rejects_bad_input(store, tmp_path, over, message):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        data = _form(await csrf(c, "/admin/new"), **over)
        r = await c.post("/admin/experiments", data=data)
    assert r.status_code == 400 and message in html.unescape(r.text)
    assert [_field(r.text, n) for n in FIELDS] == [data[n] for n in FIELDS]  # lo escrito vuelve al formulario
    assert await store.list_experiments() == [] and queue.ids == []


@pytest.mark.db
async def test_rejected_form_escapes_what_was_typed(store, tmp_path):
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        r = await c.post("/admin/experiments", data=_form(await csrf(c, "/admin/new"), brand="<i>Acme</i>",
                                                          sources="\n".join(f"site{i}.com" for i in range(11))))
    assert r.status_code == 400
    assert "&lt;i&gt;Acme&lt;/i&gt;" in r.text and "<i>Acme</i>" not in r.text


@pytest.mark.db
async def test_live_mode_rejects_an_estimate_over_the_cap(store, tmp_path):
    queue = MemoryQueue()
    async with _client(_app(store, tmp_path, queue=queue, engine_mode="live", max_experiment_usd=1.0)) as c:
        await login(c)
        r = await c.post("/admin/experiments", data=_form(await csrf(c, "/admin/new")))
    assert r.status_code == 400 and "exceeds the 1.00 USD limit per experiment" in r.text
    assert await store.list_experiments() == [] and queue.ids == []


@pytest.mark.db
async def test_estimate_fragment_shows_runs_and_cost(store, tmp_path):
    sizes = dict(n_b0=6, n_sb=2, n_arm=3)
    async with _client(_app(store, tmp_path, **sizes)) as c:
        await login(c)
        token = await csrf(c, "/admin/new")
        r = await c.post("/admin/estimate", data=_form(token))
        study = await c.post("/admin/estimate", data=_form(token, brand="", sources=""))
        bad = await c.post("/admin/estimate", data=_form(token, sources="g2.com, g2.com"))
    assert r.status_code == 200 and "<html" not in r.text  # un fragmento, no una página
    assert f"{estimate_experiment_runs(2, **sizes)} runs" in r.text
    assert f"{estimate_experiment_cost(2, **sizes):.2f} USD" in r.text
    assert "Replay mode — no API cost" in r.text
    assert f"{estimate_experiment_runs(0, **sizes)} runs" in study.text and "study mode" in study.text.lower()
    assert bad.status_code == 200 and "Duplicate source: g2.com" in bad.text  # htmx no pega respuestas 4xx


@pytest.mark.db
async def test_estimate_in_live_mode_warns_about_real_money(store, tmp_path):
    async with _client(_app(store, tmp_path, engine_mode="live")) as c:
        await login(c)
        r = await c.post("/admin/estimate", data=_form(await csrf(c, "/admin/new")))
    assert r.status_code == 200 and "real money" in r.text and "Replay mode" not in r.text


@pytest.mark.db
async def test_new_form_posts_the_estimate_with_htmx(store, tmp_path):
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        page = (await c.get("/admin/new")).text
    assert '<form id="new-experiment" method="post" action="/admin/experiments"' in page
    assert 'hx-post="/admin/estimate"' in page and 'hx-include="#new-experiment"' in page
    assert "One per line or comma-separated; up to 10" in page
    assert [_field(page, n) for n in FIELDS] == [""] * 5


@pytest.mark.db
async def test_load_demo_inputs_needs_replay_mode_and_demo_json(store, tmp_path):
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        page = (await c.get("/admin/new")).text
        assert "Load demo inputs" not in page and "<title>New experiment · Acme</title>" in page  # sin demo.json
        (tmp_path / "demo.json").write_text(json.dumps(DEMO), encoding="utf-8")
        page = (await c.get("/admin/new")).text
        assert "Load demo inputs" in page and 'href="/admin/new?demo=1"' in page
        assert _field(page, "sources") == ""  # el formulario sigue vacío hasta pedir la demo
        filled = (await c.get("/admin/new?demo=1")).text
    assert [_field(filled, n) for n in FIELDS] == [
        Q, "Monday", "monday.com, Monday CRM", "HubSpot|HubSpot CRM, Salesforce", "g2.com\ncapterra.com"]
    assert f"{estimate_experiment_runs(2)} runs" in filled  # con la demo cargada, la estimación ya se ve
    async with _client(_app(store, tmp_path, engine_mode="live")) as c:  # en live no se ofrece la demo
        await login(c)
        assert "Load demo inputs" not in (await c.get("/admin/new")).text
        assert _field((await c.get("/admin/new?demo=1")).text, "query") == ""


@pytest.mark.db
async def test_load_demo_inputs_ignores_a_malformed_demo_json(store, tmp_path):
    (tmp_path / "demo.json").write_text(json.dumps({"query": 3, "brand": None, "sources": ["g2.com", 7],
                                                    "competitors": "HubSpot"}), encoding="utf-8")
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        filled = (await c.get("/admin/new?demo=1")).text
    assert [_field(filled, n) for n in FIELDS] == ["", "", "", "", "g2.com"]


class ArmsAtEnqueue(MemoryQueue):
    """Anota qué brazos tenía el experimento en el momento de encolarlo."""

    def __init__(self, store):
        super().__init__()
        self.store, self.arms = store, None

    async def enqueue_experiment(self, exp_id: int) -> None:
        self.arms = [a.code for a in await self.store.arm_specs(exp_id)]
        await super().enqueue_experiment(exp_id)


@pytest.mark.db
async def test_create_applies_the_recorded_demo_arms_before_enqueueing(store, tmp_path):
    arms = [{"code": "B0", "kind": "baseline", "blocked": [], "target": None, "dose": 0, "search": True, "n": 2},
            {"code": "PL:p3.com", "kind": "placebo", "blocked": ["p3.com", "www.p3.com"], "target": "p3.com",
             "dose": None, "search": True, "n": 2}]
    (tmp_path / "demo.json").write_text(json.dumps({**DEMO, "arms": arms, "notes": ["recorded note"]}),
                                        encoding="utf-8")
    queue = ArmsAtEnqueue(store)
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        filled = (await c.get("/admin/new?demo=1")).text
        data = {n: _field(filled, n) for n in (*FIELDS, "csrf", "form_id")}  # lo que manda el formulario lleno
        exp_id = _created_id(await c.post("/admin/experiments", data=data))
    assert queue.ids == [exp_id] and queue.arms == ["B0", "PL:p3.com"]
    assert (await store.get_experiment(exp_id))["notes"] == ["recorded note"]


# --- detalle: progreso, reanudar, cancelar, publicar ---

@pytest.mark.db
async def test_progress_partial_stops_polling_when_done(store, tmp_path):
    eid = await _experiment(store)
    await store.ensure_arms(eid, baseline_arms(2, 1))
    poll = f'hx-get="/admin/experiments/{eid}/progress"'
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        detail = (await c.get(f"/admin/experiments/{eid}")).text
        assert poll in detail and 'hx-trigger="every 3s"' in detail
        r = await c.get(f"/admin/experiments/{eid}/progress")
        assert r.status_code == 200 and "<html" not in r.text
        assert poll in r.text and 'hx-trigger="every 3s"' in r.text and "0 of 3 runs" in r.text
        await store.set_status(eid, "running", phase="baseline")
        await store.finish_run(f"{eid}|B0|0", _result("https://g2.com/a"), [], 0.0)
        r = await c.get(f"/admin/experiments/{eid}/progress")
        assert poll in r.text and "1 of 3 runs" in r.text
        for status in ("done", "error", "paused_budget"):
            await store.set_status(eid, status)
            r = await c.get(f"/admin/experiments/{eid}/progress")
            assert r.status_code == 200 and "hx-trigger" not in r.text and "hx-get" not in r.text, status
            assert "hx-trigger" not in (await c.get(f"/admin/experiments/{eid}")).text, status


@pytest.mark.db
async def test_progress_shows_cost_only_in_live_mode(store, tmp_path):
    replay = await _experiment(store)
    live = await _experiment(store, engine_mode="live")
    for eid in (replay, live):
        await store.ensure_arms(eid, baseline_arms(1, 0))
        await store.finish_run(f"{eid}|B0|0", _result(cost=0.25), [], 0.0)
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        replay_page = (await c.get(f"/admin/experiments/{replay}/progress")).text
        live_page = (await c.get(f"/admin/experiments/{live}/progress")).text
    assert "Replay mode — no API cost" in replay_page
    assert "0.25 USD" in live_page and "Replay mode" not in live_page


@pytest.mark.db
async def test_resume_requeues_paused(store, tmp_path):
    queue = MemoryQueue()
    eid = await _experiment(store)
    await store.set_status(eid, "paused_budget", phase="interventions", error="12 of 300 failed runs in baseline")
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        assert f'action="/admin/experiments/{eid}/resume"' in (await c.get(f"/admin/experiments/{eid}")).text
        r = await c.post(f"/admin/experiments/{eid}/resume", data={"csrf": await csrf(c, "/admin")})
    assert (r.status_code, r.headers["location"]) == (303, f"/admin/experiments/{eid}")
    e = await store.get_experiment(eid)
    assert (e["status"], e["error"], e["phase"]) == ("queued", None, "interventions")
    assert queue.ids == [eid]


@pytest.mark.db
async def test_resume_works_from_error_and_changes_nothing_in_other_states(store, tmp_path):
    queue = MemoryQueue()
    failed = await _experiment(store)
    await store.set_status(failed, "error", error="Cancelled by admin")
    others = {status: await _experiment(store, status=status) for status in ("queued", "running", "done")}
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        token = await csrf(c, "/admin")
        for eid in (failed, *others.values()):
            r = await c.post(f"/admin/experiments/{eid}/resume", data={"csrf": token})
            assert (r.status_code, r.headers["location"]) == (303, f"/admin/experiments/{eid}")
        for eid in others.values():
            assert "/resume" not in (await c.get(f"/admin/experiments/{eid}")).text
    assert queue.ids == [failed]
    assert ((await store.get_experiment(failed))["status"], (await store.get_experiment(failed))["error"]) == (
        "queued", None)
    assert {s: (await store.get_experiment(eid))["status"] for s, eid in others.items()} == {
        "queued": "queued", "running": "running", "done": "done"}


@pytest.mark.db
async def test_resume_refuses_an_experiment_from_the_other_engine_mode(store, tmp_path):
    queue = MemoryQueue()
    eid = await _experiment(store, engine_mode="live")
    await store.set_status(eid, "paused_budget")
    async with _client(_app(store, tmp_path, queue=queue)) as c:  # este servidor corre en replay
        await login(c)
        r = await c.post(f"/admin/experiments/{eid}/resume", data={"csrf": await csrf(c, "/admin")})
    assert r.status_code == 409
    assert "created in live mode" in r.text and "runs in replay mode" in r.text
    assert (await store.get_experiment(eid))["status"] == "paused_budget" and queue.ids == []


@pytest.mark.db
@pytest.mark.parametrize("status", ["queued", "running", "paused_budget"])
async def test_cancel_marks_the_experiment_as_error_without_enqueueing(store, tmp_path, status):
    queue = MemoryQueue()
    eid = await _experiment(store, status=status)
    async with _client(_app(store, tmp_path, queue=queue)) as c:
        await login(c)
        detail = (await c.get(f"/admin/experiments/{eid}")).text
        assert f'action="/admin/experiments/{eid}/cancel"' in detail and CANCEL_NOTE in detail
        r = await c.post(f"/admin/experiments/{eid}/cancel", data={"csrf": await csrf(c, "/admin")})
    assert (r.status_code, r.headers["location"]) == (303, f"/admin/experiments/{eid}")
    e = await store.get_experiment(eid)
    assert (e["status"], e["error"]) == ("error", "Cancelled by admin") and queue.ids == []


@pytest.mark.db
@pytest.mark.parametrize("status, error", [("done", None), ("error", "no brands recommended in baseline")])
async def test_cancel_leaves_done_and_error_alone(store, tmp_path, status, error):
    eid = await _experiment(store)
    await store.set_status(eid, status, error=error)
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        assert "/cancel" not in (await c.get(f"/admin/experiments/{eid}")).text
        r = await c.post(f"/admin/experiments/{eid}/cancel", data={"csrf": await csrf(c, "/admin")})
    assert (r.status_code, r.headers["location"]) == (303, f"/admin/experiments/{eid}")
    e = await store.get_experiment(eid)
    assert (e["status"], e["error"]) == (status, error)


@pytest.mark.db
async def test_publish_toggles_is_public(store, tmp_path):
    eid = await _experiment(store, status="done")
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        token = await csrf(c, "/admin")
        for expected in (True, False):
            r = await c.post(f"/admin/experiments/{eid}/publish", data={"csrf": token})
            assert (r.status_code, r.headers["location"]) == (303, f"/admin/experiments/{eid}")
            assert (await store.get_experiment(eid))["is_public"] is expected


@pytest.mark.db
async def test_unknown_experiment_is_404(store, tmp_path):
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        token = await csrf(c, "/admin")
        for path in ("/admin/experiments/999", "/admin/experiments/999/progress", "/admin/experiments/999/runs.csv"):
            assert (await c.get(path)).status_code == 404, path
        for action in ("resume", "cancel", "publish"):
            assert (await c.post(f"/admin/experiments/999/{action}", data={"csrf": token})).status_code == 404


# --- CSV ---

@pytest.mark.db
async def test_runs_csv_header(store, tmp_path):
    eid = await _experiment(store)
    async with _client(_app(store, tmp_path)) as c:
        await login(c)
        assert "runs.csv" not in (await c.get(f"/admin/experiments/{eid}")).text  # sin corridas no hay enlace
        src = ArmSpec("SRC:g2.com", "source", ("g2.com", "www.g2.com"), "g2.com", None, True, 1)
        await store.ensure_arms(eid, [*baseline_arms(2, 1), src])
        await store.finish_run(f"{eid}|B0|0", _result("https://g2.com/a"),
                               [{"brand": "monday", "label": "recommended", "rank": 1}], 0.0)
        await store.finish_run(f"{eid}|SRC:g2.com|0", _result("https://www.g2.com/b", "https://capterra.com/c"),
                               [{"brand": "hubspot", "label": "recommended", "rank": 1}], 0.0)
        await store.fail_run(f"{eid}|B0|1", "boom", 0.002)
        assert f'href="/admin/experiments/{eid}/runs.csv"' in (await c.get(f"/admin/experiments/{eid}")).text
        r = await c.get(f"/admin/experiments/{eid}/runs.csv")
    assert r.status_code == 200 and r.headers["content-type"] == "text/csv; charset=utf-8"
    assert r.headers["content-disposition"] == f'attachment; filename="experiment-{eid}-runs.csv"'
    assert r.text.splitlines()[0] == CSV_HEADER
    rows = {row["key"]: row for row in csv.DictReader(io.StringIO(r.text))}
    cols = ("arm", "kind", "idx", "status", "recommended", "n_results", "leak", "searches", "stop_reason", "cost_usd")
    assert {k: tuple(row[c] for c in cols) for k, row in rows.items()} == {
        f"{eid}|B0|0": ("B0", "baseline", "0", "ok", "1", "1", "0", "1", "end_turn", "0.010000"),
        f"{eid}|B0|1": ("B0", "baseline", "1", "error", "", "", "", "", "", "0.002000"),
        f"{eid}|SB|0": ("SB", "no_search", "0", "pending", "", "", "", "", "", "0.000000"),
        f"{eid}|SRC:g2.com|0": ("SRC:g2.com", "source", "0", "ok", "0", "2", "1", "1", "end_turn", "0.010000"),
    }
