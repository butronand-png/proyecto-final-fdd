# Plan de construcción del MVP: experimento de fuentes

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Para el 16 de diciembre:
- Un admin lanza desde la web un experimento sobre una pregunta de compra y recibe un reporte de una página con el efecto causal de cada fuente.
- Hay un estudio público de CRMs.
- Todo corre con `docker compose up`, en vivo o en repetición sin internet.

**Architecture:**
- FastAPI con Jinja2 y HTMX sirve las páginas públicas, el admin y los reportes.
- Un worker de arq toma los experimentos de la cola en Redis y los ejecuta con el motor (Claude o repetición), con límite de tasa y topes de gasto.
- Postgres guarda experimentos, brazos, corridas y reportes, con SQL directo vía psycopg 3.
- Las funciones de dominios, estadística, brazos y reporte son puras (no tocan red ni base) y se prueban solas.

**Tech Stack:** Python 3.12, FastAPI, Jinja2, HTMX, Chart.js, arq, Redis 7, Postgres 16, psycopg 3, SDK `anthropic`, tldextract, pydantic-settings, pytest, uv, Docker Compose y Caddy.

**Spec:** `diseno/2026-12-02-quitafuentes-saas-diseno.md`. Las secciones 6–12 son la base; la 18 y la 19 mandan sobre ellas. El código de referencia es `spike-dia1/prueba.py`, con sus datos en `spike-dia1/datos/`.

## Global Constraints

- **Versiones:** Python ≥ 3.12 (imagen `python:3.12-slim`), Postgres 16 y Redis 7. Las dependencias se manejan con uv: `pyproject.toml` y `uv.lock` van en la raíz del repo.
- **Motor:**
  - modelo `claude-haiku-5-5`;
  - herramienta `web_search_20260318` con `allowed_callers: ["direct"]` y `max_uses: 5`;
  - sin system prompt y con la temperatura por omisión;
  - `max_tokens: 4096`.
- **Extracción:** `claude-haiku-5-5` con `tool_choice` forzado a la herramienta `record_brands`.
- **Precios en USD:**
  - Haiku 5.5: 0.10 por millón de tokens de entrada y 0.50 por millón de salida. Si una petición pasa de 100,000 tokens de entrada, toda se cobra a 0.50 / 2.50 (supuesto conservador).
  - Búsqueda: 10 por cada 1,000.
  - Estimaciones: 0.0165 por corrida con búsqueda y 0.0006 por corrida sin búsqueda. Las dos ya incluyen la extracción.
- **Brazos y corridas por experimento:**

  | Brazo | Corridas |
  |---|---|
  | B0 | 60 |
  | SB | 20 |
  | `SRC:<fuente>` (máximo 10 fuentes; en modo estudio, las 5 primeras de B0) | 30 c/u |
  | D2, D4, D8, D16 | 30 c/u |
  | `PL:<dominio>` (2 brazos) | 30 c/u |
  | P16 | 30 |

- **Etiquetas por fuente:**
  - q < 0.10: "Moves your rate".
  - q ≥ 0.10 y |efecto| ≥ 0.10: "Possible effect".
  - En los demás casos: "No detectable effect at this sample size".
- **Alertas de calidad:** fugas > 2 % y respuestas cortadas > 5 %.
- **Topes y modo por omisión:** `MAX_DAILY_USD=40`, `MAX_EXPERIMENT_USD=15` y `ENGINE_MODE=replay`.
- **Nombres:** la interfaz y el reporte van en inglés. El nombre público sale solo de `PRODUCT_NAME`. Ni "Quitafuentes" ni "Jenga" aparecen en ninguna plantilla.
- **Avisos fijos:** el texto exacto de la sección 19.4 del diseño va en el reporte, en el estudio y en la metodología.
- **Redacción:**
  - Se describen mediciones, no juicios.
  - Nunca se promete "get recommended by AI".
  - Nunca se venden colocaciones.
- **Gasto:**
  - Ninguna prueba llama a la API real; todas usan clientes falsos (`tests/fakes.py`).
  - Cada paso que gasta dinero está marcado con 💲 y necesita la luz verde de André en la conversación.
- **Secretos:** solo en `.env`, que no se sube. `.env.example` no lleva secretos.
- **Sin internet:**
  - HTMX y Chart.js van en `app/web/static/vendor/`.
  - tldextract se usa con `suffix_list_urls=()`.
- **Git:**
  - Se trabaja en ramas y se integra con pull requests a `main`.
  - Los commits salen con la identidad de git de André, sin líneas de coautor.
  - Los mensajes de commit van en español.

## Review Focus

1. **Fuentes escritas a mano.** Pueden traer esquema, mayúsculas, `www.`, `?utm=`, `/` al final o venir repetidas. Se normalizan, y las repetidas se rechazan con un mensaje que nombra la entrada. Lo prueban la Task 3 (`parse_sources`) y la Task 13 (el formulario).
2. **Una fuente que Claude nunca leyó en B0.** Su brazo corre, y el reporte la marca "not retrieved in baseline" en vez de inventarle un lugar por frecuencia. Lo prueba la Task 9.
3. **La marca del cliente con 0 % en B0.** El reporte lo dice arriba ("Claude did not recommend … in the baseline") y no presenta caídas. Lo prueba la Task 9.
4. **El worker se reinicia a media corrida.** Al retomar no repite corridas ni cobra doble. Lo prueba la Task 10.
5. **Se alcanza el tope a media fase.** El experimento queda `paused_budget` y se puede reanudar desde el admin. Lo prueban la Task 10 y la Task 13.

## Tareas por día (sección 19.6 del diseño)

| Día | Tareas | Pasos 💲 (con el OK de André) |
|---|---|---|
| Mié 9 | 1 y 2. El kit de etiquetado le llega a Emiliano hoy | — |
| Jue 10 | 3 a 6 | Prueba de rutas (Task 12, paso 3), unos 0.30 USD |
| Vie 11 | 7 a 11 | Evaluación de la extracción con las etiquetas de Emiliano, unos 0.05 USD |
| Sáb 12 | Resto de la 12, 13 y 14 | Grabar la demo, unos 9.4 USD |
| Dom 13 | 15, 16 y 17 | El estudio, unos 69 USD, solo con "correlo" |
| Lun 14 | 18 y los ajustes de la página del estudio | — |
| Mar 15 | Colchón: README y evidencia | — |

---

## Mapa de archivos

```
pyproject.toml  uv.lock  Dockerfile  compose.yaml  Caddyfile  .env.example  README.md
app/
  config.py      Settings y get_settings
  domains.py     Source, registrable_domain, normalize_source, parse_sources, block_entries, is_blocked
  stats.py       wilson, newcombe_diff, fisher_two_sided, benjamini_hochberg, cochran_armitage, spearman
  pricing.py     Usage, usage_from_sdk, usage_cost, estimate_experiment_cost
  engine.py      RunRequest, RunResult, ClaudeEngine, ReplayEngine, ReplayMiss, make_engine
  extract.py     BrandLabel, normalize_brand, AliasMap, ClaudeExtractor, NullExtractor, recommended_brands, make_extractor
  arms.py        ArmSpec, baseline_arms, domain_frequency, intervention_arms
  schema.sql     tablas (idempotente)
  store.py       Store (psycopg 3, async)
  report.py      build_report, pct, LABEL_*
  study.py       aggregate_study
  limiter.py     NoopLimiter, RedisWindowLimiter
  pipeline.py    run_experiment
  worker.py      experiment_job, WorkerSettings
  web/main.py    create_app, ArqQueue, MemoryQueue
  web/security.py  sesión de admin, CSRF, contador de intentos por IP
  web/templates/ base, landing, methodology, privacy, terms, study, report, admin/*
  web/static/    style.css, vendor/htmx.min.js, vendor/chart.umd.min.js
scripts/         labeling_kit, eval_extraction, seed_domain_pool, probe_path_blocking, launch, export_replay, import_reports, create_study
data/            labels/, replay/, study/, probes/
tests/           conftest.py, fakes.py y un test_<módulo>.py por módulo
```

---

### Task 1: Esqueleto del repo

**Files:**
- Create: `pyproject.toml`, `app/__init__.py`, `app/config.py`, `app/web/__init__.py`, `app/web/main.py`, `scripts/__init__.py`, `Dockerfile`, `compose.yaml`, `.env.example`
- Test: `tests/__init__.py`, `tests/conftest.py`, `tests/test_config.py`, `tests/test_health.py`

**Interfaces:**
- Produces:
  - `Settings` (pydantic-settings; lee `.env` y variables de entorno, ignora las desconocidas). Campos y valores por omisión:
    - `product_name="Untitled"`
    - `environment: Literal["dev","prod"]="dev"`
    - `database_url="postgresql://app:app@localhost:5432/app"`
    - `redis_url="redis://localhost:6379/0"`
    - `engine_mode: Literal["live","replay"]="replay"`
    - `anthropic_api_key: str | None=None`
    - `engine_model="claude-haiku-5-5"`, `extract_model="claude-haiku-5-5"`
    - `search_tool_version="web_search_20260318"`
    - `max_uses=5`, `max_tokens=4096`
    - `max_concurrency=12`, `runs_per_minute=60`
    - `max_daily_usd=40.0`, `max_experiment_usd=15.0`
    - `replay_path="data/replay/demo.jsonl"`
    - `admin_password: str | None=None`
    - `secret_key="dev-only-change-me"`
    - `contact_email=""`
    - `n_b0=60`, `n_sb=20`, `n_arm=30`
  - Validador: con `environment="prod"`, `secret_key` debe tener al menos 32 caracteres y no ser el valor por omisión, y `admin_password` es obligatorio. Si no, lanza `ValueError`.
  - `get_settings() -> Settings` (con `lru_cache`).
  - `create_app(settings: Settings | None = None) -> FastAPI` con `GET /healthz`, que responde `{"ok": true}`. Las Tasks 13–16 le agregan parámetros con valor por omisión.
- **pyproject:**
  - Dependencias: `fastapi>=0.115`, `uvicorn[standard]>=0.32`, `jinja2>=3.1`, `python-multipart>=0.0.12`, `itsdangerous>=2.2`, `pydantic-settings>=2.6`, `psycopg[binary,pool]>=3.2`, `arq>=0.26`, `anthropic>=2.16`, `tldextract>=5.4`, `httpx>=0.27`.
  - Grupo `dev`: `pytest>=8.3`, `pytest-asyncio>=0.24`.
  - `[tool.pytest.ini_options]`: `asyncio_mode="auto"`, `pythonpath=["."]`, `testpaths=["tests"]` y `markers=["db: necesita Postgres (TEST_DATABASE_URL)"]`.

- [ ] **Step 1: Escribe las pruebas**

```python
# tests/test_config.py
import pytest
from app.config import Settings

def test_defaults_are_safe():
    s = Settings(_env_file=None)
    assert s.engine_mode == "replay"
    assert (s.max_tokens, s.max_uses, s.search_tool_version) == (4096, 5, "web_search_20260318")
    assert (s.n_b0, s.n_sb, s.n_arm) == (60, 20, 30)
    assert (s.max_daily_usd, s.max_experiment_usd) == (40.0, 15.0)

def test_prod_requires_real_secrets():
    with pytest.raises(ValueError):
        Settings(_env_file=None, environment="prod")
    Settings(_env_file=None, environment="prod", secret_key="x" * 32, admin_password="pw")

# tests/test_health.py
from fastapi.testclient import TestClient
from app.config import Settings
from app.web.main import create_app

def test_healthz():
    assert TestClient(create_app(Settings(_env_file=None))).get("/healthz").json() == {"ok": True}
```

- [ ] **Step 2:** `uv sync` y luego `uv run pytest tests/test_config.py tests/test_health.py -v`. Se espera FAIL (no existe `app.config`).
- [ ] **Step 3:** Implementa `app/config.py` y `app/web/main.py`.
- [ ] **Step 4:** Implementa los archivos de Docker:
  - **`Dockerfile`:**
    - parte de `python:3.12-slim` y copia `uv` desde `ghcr.io/astral-sh/uv:0.9`;
    - corre `uv sync --frozen --no-dev --no-install-project`;
    - copia `app/`, `scripts/` y `data/`;
    - usa un usuario sin privilegios;
    - `CMD ["uvicorn","--factory","app.web.main:create_app","--host","0.0.0.0","--port","8000"]`.
  - **`compose.yaml`:**
    - `db`: `postgres:16-alpine`, usuario, contraseña y base `app`, volumen `pgdata`, healthcheck con `pg_isready`, puerto `127.0.0.1:5432` y `mem_limit: 512m`;
    - `redis`: `redis:7-alpine`, puerto `127.0.0.1:6379` y `mem_limit: 128m`;
    - `web`: `build: .`, `env_file: [{path: .env, required: false}]`, `DATABASE_URL`/`REDIS_URL` apuntando a los servicios, `depends_on` con `db` sano, puerto `127.0.0.1:8000` y `mem_limit: 512m`.
  - **`.env.example`:** todas las variables de `Settings` con valores de desarrollo; `ANTHROPIC_API_KEY=` vacía.
- [ ] **Step 5:** `uv run pytest -v` debe dar PASS. Después, `docker compose up -d --build db redis web && curl -s localhost:8000/healthz` debe imprimir `{"ok":true}`.
- [ ] **Step 6:** Commit con `git add` de los archivos de la tarea y `uv.lock`, y el mensaje `Esqueleto: configuración, /healthz, Dockerfile y Compose`.

---

### Task 2: Kit de etiquetado para Emiliano

**Files:**
- Create: `scripts/labeling_kit.py`, `data/labels/INSTRUCCIONES.md`, `data/labels/plantilla.csv`, `data/labels/muestra.csv` (generado)
- Test: `tests/test_labeling_kit.py`

**Interfaces:**
- Produces:
  - `sample_runs(runs: list[dict], n: int, seed: int) -> list[dict]`.
  - `muestra.csv`, con columnas `run_key,query,answer,cited_domains`.
  - `plantilla.csv`, con columnas `run_key,brand,label,rank`.
  - Las etiquetas válidas son `recomendada`, `condicional` y `no_recomendada`.

- [ ] **Step 1: Escribe las pruebas**

```python
from collections import Counter
from scripts.labeling_kit import sample_runs

def _runs():
    out = [{"key": f"efecto|q{q}|{a}|{i}", "qid": f"q{q}", "arm": a, "test": "efecto",
            "text": f"answer {q}{a}{i}", "cited": []}
           for q in range(1, 7) for a in ("B0", "SB", "D10") for i in range(20)]
    out.append({"key": "efecto|q1|B0|99", "qid": "q1", "arm": "B0", "test": "efecto", "text": "x", "error": "boom"})
    out.append({"key": "efecto|q1|B0|98", "qid": "q1", "arm": "B0", "test": "efecto", "text": "   "})
    return out

def test_sample_is_stratified_deterministic_and_unique():
    s1 = sample_runs(_runs(), 200, seed=20261209)
    s2 = sample_runs(_runs(), 200, seed=20261209)
    assert [r["key"] for r in s1] == [r["key"] for r in s2]
    assert len({r["key"] for r in s1}) == len(s1) == 200
    per_q = Counter(r["qid"] for r in s1)
    assert max(per_q.values()) - min(per_q.values()) <= 1

def test_sample_skips_errors_and_empty_text():
    keys = {r["key"] for r in sample_runs(_runs(), 360, seed=1)}
    assert "efecto|q1|B0|99" not in keys and "efecto|q1|B0|98" not in keys
```

- [ ] **Step 2:** `uv run pytest tests/test_labeling_kit.py -v`. Se espera FAIL.
- [ ] **Step 3:** Implementa `sample_runs`:
  - descarta las corridas con `error`, las de texto vacío y las de `test == "cuenta"`;
  - agrupa por `qid`; dentro de cada grupo, baraja con `random.Random(seed)` e intercala los brazos uno por uno;
  - toma los grupos por turnos hasta llegar a `n`.

  `main()` lee `spike-dia1/datos/corridas.jsonl` y escribe los dos CSV en UTF-8. La pregunta se toma del texto de `QUERIES`, que se copia de `spike-dia1/prueba.py`. La columna `cited_domains` une los dominios con ` | `.
- [ ] **Step 4:** Escribe `INSTRUCCIONES.md` en español:
  - la tabla de reglas de la sección 7.3 del diseño;
  - se llena una fila por cada marca de la respuesta, y `rank` es el orden de aparición;
  - la entrega va en `data/labels/etiquetas_emiliano.csv`, en la rama `etiquetas-emiliano`, con un pull request a `main`;
  - la fecha de entrega es el viernes 11;
  - un ejemplo resuelto con dos respuestas.
- [ ] **Step 5:** `uv run pytest tests/test_labeling_kit.py -v` debe dar PASS. Luego, `uv run python -m scripts.labeling_kit && wc -l data/labels/muestra.csv` debe dar 201 líneas o más, porque hay respuestas con saltos de línea.
- [ ] **Step 6:** Commit con el mensaje `Kit de etiquetado para Emiliano (200 respuestas del día 1)`.

---

### Task 3: Dominios y fuentes (`app/domains.py`)

**Files:** Create `app/domains.py`. Test: `tests/test_domains.py`.

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) class Source: host: str; path: str = ""` con la propiedad `label -> str`, que devuelve `host` o `host/path`.
  - `registrable_domain(url_or_host: str) -> str`.
  - `normalize_source(raw: str) -> Source`. Lanza `ValueError` si la entrada no es válida.
  - `parse_sources(text: str, limit: int = 10) -> list[Source]`. Acepta una fuente por línea o separadas por comas.
  - `block_entries(src: Source) -> list[str]`.
  - `is_blocked(url: str, entries: Sequence[str]) -> bool`.

- [ ] **Step 1: Escribe las pruebas**

```python
import pytest
from app.domains import Source, block_entries, is_blocked, normalize_source, parse_sources, registrable_domain

@pytest.mark.parametrize("raw,host,path", [
    ("g2.com", "g2.com", ""),
    ("https://www.G2.com/", "g2.com", ""),
    ("https://www.g2.com/categories/crm/?utm_source=x#top", "g2.com", "categories/crm"),
    ("blog.hubspot.com", "blog.hubspot.com", ""),
    ("http://news.bbc.co.uk/x", "news.bbc.co.uk", "x"),
    ("g2.com/categories/*", "g2.com", "categories/*"),
])
def test_normalize_source(raw, host, path):
    assert normalize_source(raw) == Source(host, path)

@pytest.mark.parametrize("raw", ["", "localhost", "192.168.0.1", "com", "not a domain", "*.g2.com", "g2.com/a/*/b"])
def test_normalize_source_rejects(raw):
    with pytest.raises(ValueError):
        normalize_source(raw)

def test_parse_sources_dedupes_by_rejecting_and_limits():
    assert [s.label for s in parse_sources("g2.com, capterra.com\nreddit.com/r/crm")] == \
        ["g2.com", "capterra.com", "reddit.com/r/crm"]
    with pytest.raises(ValueError, match="g2.com"):
        parse_sources("g2.com\nhttps://www.g2.com/")
    with pytest.raises(ValueError, match="10"):
        parse_sources("\n".join(f"site{i}.com" for i in range(11)))

def test_block_entries():
    assert block_entries(Source("g2.com")) == ["g2.com", "www.g2.com"]
    assert block_entries(Source("g2.com", "categories/crm")) == ["g2.com/categories/crm", "www.g2.com/categories/crm"]
    assert block_entries(Source("blog.hubspot.com")) == ["blog.hubspot.com"]

@pytest.mark.parametrize("url,entries,expected", [
    ("https://www.g2.com/categories/crm", ["g2.com"], True),
    ("https://learn.g2.com/x", ["g2.com"], True),
    ("https://notg2.com/x", ["g2.com"], False),
    ("https://www.g2.com/categories/crm/reviews", ["g2.com/categories/crm"], True),
    ("https://www.g2.com/categories/crmx", ["g2.com/categories/crm"], False),
    ("https://www.g2.com/products/hubspot", ["g2.com/categories/crm"], False),
    ("https://g2.com/categories/anything", ["g2.com/categories/*"], True),
])
def test_is_blocked(url, entries, expected):
    assert is_blocked(url, entries) is expected

def test_registrable_domain():
    assert registrable_domain("https://www.blog.hubspot.com/x") == "hubspot.com"
    assert registrable_domain("news.bbc.co.uk") == "bbc.co.uk"
```

- [ ] **Step 2:** `uv run pytest tests/test_domains.py -v`. Se espera FAIL.
- [ ] **Step 3:** Implementa:
  - **tldextract:** se usa `TLDExtract(suffix_list_urls=())`.
  - **`normalize_source`:**
    - si la entrada no trae esquema, antepone `https://` y la separa con `urlsplit`;
    - pasa el host a minúsculas y le quita un `www.` inicial;
    - rechaza hosts que sean IP, de una sola etiqueta, sufijos públicos, `localhost` o que tengan `*`;
    - limpia el path de `/` al inicio y al final y le quita query y fragmento;
    - acepta `*` solo como último segmento.
  - **`block_entries`:** agrega la variante `www.` solo si `host == registrable_domain(host)`.
  - **`is_blocked`:**
    - el host coincide si es igual o termina en `.` + host;
    - si la entrada trae path, el path de la URL debe ser igual o empezar con `path + "/"`;
    - un path que termina en `*` coincide con el prefijo.
- [ ] **Step 4:** `uv run pytest tests/test_domains.py -v` debe dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Dominios: normalización de fuentes, listas de bloqueo y detección de fugas`.

---

### Task 4: Estadística (`app/stats.py`)

**Files:** Create `app/stats.py`. Test: `tests/test_stats.py`.

**Interfaces:**
- Produces:
  - `wilson(k: int, n: int) -> tuple[float, float]`. Con `n == 0` devuelve `(0.0, 1.0)`.
  - `newcombe_diff(k1, n1, k2, n2) -> tuple[float, float, float]`. Devuelve `(p1 - p2, lo, hi)` con el método 10 de Newcombe.
  - `fisher_two_sided(a, b, c, d) -> float`.
  - `benjamini_hochberg(pvals: list[float]) -> list[float]`. Devuelve q en el orden original.
  - `cochran_armitage(ks: list[int], ns: list[int], doses: list[float]) -> tuple[float, float]`. Devuelve `(z, p)`, de dos colas, y `(0.0, 1.0)` si la varianza es 0.
  - `spearman(x, y) -> float`. Devuelve `nan` si una serie es constante.
  - Se usa `z = 1.959963984540054`.

- [ ] **Step 1: Escribe las pruebas.** Los valores se calcularon el 9 de diciembre y los de referencia coinciden con la literatura (Newcombe 1998 y la prueba del té de Fisher).

```python
import math, pytest
from app.stats import benjamini_hochberg, cochran_armitage, fisher_two_sided, newcombe_diff, spearman, wilson

def test_wilson():
    assert wilson(8, 10) == pytest.approx((0.4902, 0.9433), abs=1e-4)
    assert wilson(0, 10) == pytest.approx((0.0, 0.2775), abs=1e-4)
    assert wilson(33, 40) == pytest.approx((0.6805, 0.9125), abs=1e-4)
    assert wilson(0, 0) == (0.0, 1.0)

def test_newcombe_matches_newcombe_1998():
    assert newcombe_diff(56, 70, 48, 80) == pytest.approx((0.2, 0.0524, 0.3339), abs=1e-4)

def test_fisher():
    assert fisher_two_sided(3, 1, 1, 3) == pytest.approx(0.4857, abs=1e-4)
    assert fisher_two_sided(33, 7, 4, 26) == pytest.approx(6.466e-9, rel=1e-3)

def test_benjamini_hochberg():
    assert benjamini_hochberg([0.01, 0.04, 0.03, 0.20]) == pytest.approx([0.04, 0.05333, 0.05333, 0.2], abs=1e-5)
    assert benjamini_hochberg([]) == []

def test_cochran_armitage():
    z, p = cochran_armitage([30, 20, 15, 10, 5], [60, 30, 30, 30, 30], [0, 2, 4, 8, 16])
    assert z == pytest.approx(-3.7318, abs=1e-3) and p == pytest.approx(1.901e-4, rel=1e-2)
    assert cochran_armitage([30, 15, 15, 15, 15], [60, 30, 30, 30, 30], [0, 2, 4, 8, 16]) == (0.0, 1.0)
    assert cochran_armitage([0, 0], [10, 10], [0, 2]) == (0.0, 1.0)

def test_spearman():
    assert spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]) == pytest.approx(0.8208, abs=1e-4)
    assert spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0)
    assert math.isnan(spearman([1, 1, 1], [1, 2, 3]))
```

- [ ] **Step 2:** `uv run pytest tests/test_stats.py -v`. Se espera FAIL.
- [ ] **Step 3:** Implementa:
  - `wilson`, `fisher_two_sided`, los rangos con empates y `spearman` se portan de `spike-dia1/prueba.py`.
  - **Newcombe (método 10):** con los Wilson `(l1,u1)` y `(l2,u2)`, `lo = d - sqrt((p1-l1)² + (u2-p2)²)` y `hi = d + sqrt((u1-p1)² + (p2-l2)²)`.
  - **Cochran-Armitage:**
    - `p̄ = K/N` y `T = Σ tᵢ(kᵢ - nᵢp̄)`;
    - `V = p̄(1-p̄)[Σ nᵢtᵢ² - (Σ nᵢtᵢ)²/N]`;
    - `z = T/√V` y `p = erfc(|z|/√2)`.
- [ ] **Step 4:** `uv run pytest tests/test_stats.py -v` debe dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Estadística: Wilson, Newcombe, Fisher, BH, Cochran-Armitage y Spearman`.

---

### Task 5: Precios y motor (`app/pricing.py`, `app/engine.py`)

**Files:**
- Create: `app/pricing.py`, `app/engine.py`, `tests/fakes.py`
- Test: `tests/test_pricing.py`, `tests/test_engine.py`

**Interfaces:**
- Consumes: `registrable_domain` (Task 3) y `Settings` (Task 1).
- Produces:
  - `@dataclass(frozen=True) class Usage: input_tokens: int = 0; output_tokens: int = 0; searches: int = 0`, que admite `+`.
  - `usage_from_sdk(u) -> Usage`. La entrada suma `input_tokens`, `cache_creation_input_tokens` y `cache_read_input_tokens`; las búsquedas salen de `server_tool_use.web_search_requests`.
  - `usage_cost(u: Usage) -> float`.
  - `estimate_experiment_cost(n_sources: int, *, n_b0=60, n_sb=20, n_arm=30, n_doses=4, n_placebos=2, p16=True, study_top=5) -> float`. Con `n_sources == 0` usa `study_top`.
  - `@dataclass(frozen=True) class RunRequest: query: str; arm_code: str; idx: int; blocked: tuple[str, ...] = (); search: bool = True`.
  - `@dataclass class RunResult`, con los campos:
    - `text: str`
    - `results: list[dict]`: cada uno es `{search, pos, url, domain, title}`
    - `cited: list[dict]`: cada uno es `{url, domain, title}`
    - `usage: Usage`
    - `cost_usd: float`
    - `stop_reason: str | None`
    - `search_errors: list[str] = []`
    - `brands: list[dict] | None = None`
    - y los métodos `to_json() -> dict` y `RunResult.from_json(d)`.
  - `ClaudeEngine(client, *, model, tool_version, max_uses, max_tokens)`, con `tool(blocked) -> dict` y `async run(req) -> RunResult`.
  - `class ReplayMiss(LookupError)`.
  - `ReplayEngine(records)`, con `ReplayEngine.from_jsonl(path)` y `async run(req) -> RunResult`.
  - Cada línea de un archivo de repetición es `{"query","arm_code","idx","result": RunResult.to_json()}`.
  - `make_engine(settings) -> ClaudeEngine | ReplayEngine`. En `live` sin llave lanza `ValueError`.
  - `tests/fakes.py`:
    - `B = SimpleNamespace`;
    - `fake_message(content, stop, inp=1000, out=200, searches=0)`;
    - `class FakeMessages`, con `create(**kw)` asíncrono que guarda `calls` y devuelve las respuestas en orden;
    - `fake_client(replies)`, que devuelve `B(messages=FakeMessages(replies))`.

- [ ] **Step 1: Escribe las pruebas**

```python
# tests/test_pricing.py
import pytest
from app.pricing import Usage, estimate_experiment_cost, usage_cost

def test_usage_cost_short_and_long_prompt():
    assert usage_cost(Usage(23_213, 900, 1)) == pytest.approx(0.0127713)
    assert usage_cost(Usage(120_000, 1_000, 2)) == pytest.approx(0.0825)

def test_estimate_experiment_cost():
    assert estimate_experiment_cost(10) == pytest.approx(9.417)   # 570 con búsqueda + 20 SB
    assert estimate_experiment_cost(0) == pytest.approx(6.942)    # modo estudio: top 5

# tests/test_engine.py
import json, pytest
from app.engine import ClaudeEngine, ReplayEngine, ReplayMiss, RunRequest, RunResult
from app.pricing import Usage
from tests.fakes import B, fake_client, fake_message

def _engine(client):
    return ClaudeEngine(client, model="claude-haiku-5-5", tool_version="web_search_20260318", max_uses=5, max_tokens=4096)

async def test_follows_pause_turn_and_parses_everything():
    first = fake_message([B(type="server_tool_use"),
                          B(type="web_search_tool_result", content=[
                              B(url="https://www.g2.com/categories/crm", title="Best CRM", page_age=None),
                              B(url="https://reddit.com/r/crm", title="r/crm", page_age=None)])],
                         "pause_turn", searches=1)
    second = fake_message([B(type="text", text="Try HubSpot.",
                             citations=[B(url="https://www.g2.com/categories/crm", title="Best CRM")])],
                          "end_turn", inp=3000, out=400)
    client = fake_client([first, second])
    r = await _engine(client).run(RunRequest("best crm?", "SRC:g2.com", 0, ("g2.com", "www.g2.com"), True))
    assert [x["domain"] for x in r.results] == ["g2.com", "reddit.com"]
    assert r.cited == [{"url": "https://www.g2.com/categories/crm", "domain": "g2.com", "title": "Best CRM"}]
    assert r.usage == Usage(4000, 600, 1)
    assert r.cost_usd == pytest.approx(4000 * 0.10e-6 + 600 * 0.50e-6 + 0.01)
    assert (r.text, r.stop_reason) == ("Try HubSpot.", "end_turn")
    call = client.messages.calls[0]
    assert call["tools"] == [{"type": "web_search_20260318", "name": "web_search", "max_uses": 5,
                              "allowed_callers": ["direct"], "blocked_domains": ["g2.com", "www.g2.com"]}]
    assert call["max_tokens"] == 4096 and "system" not in call and "temperature" not in call
    assert client.messages.calls[1]["messages"][1]["role"] == "assistant"

async def test_no_search_sends_no_tools():
    client = fake_client([fake_message([B(type="text", text="HubSpot", citations=None)], "end_turn")])
    await _engine(client).run(RunRequest("q", "SB", 0, (), False))
    assert "tools" not in client.messages.calls[0]

async def test_search_error_is_recorded():
    client = fake_client([fake_message([B(type="web_search_tool_result", content=B(error_code="too_many_requests"))], "end_turn")])
    r = await _engine(client).run(RunRequest("q", "B0", 0))
    assert r.search_errors == ["too_many_requests"] and r.results == []

async def test_replay_cycles_indexes_and_misses(tmp_path):
    def rec(i):
        res = RunResult(text=f"t{i}", results=[], cited=[], usage=Usage(), cost_usd=0.0, stop_reason="end_turn",
                        brands=[{"brand": "hubspot", "raw": "HubSpot", "label": "recommended", "rank": 1}])
        return {"query": "q", "arm_code": "B0", "idx": i, "result": res.to_json()}
    p = tmp_path / "r.jsonl"
    p.write_text("\n".join(json.dumps(rec(i)) for i in range(2)))
    eng = ReplayEngine.from_jsonl(p)
    r = await eng.run(RunRequest("q", "B0", 3))
    assert r.text == "t1" and r.brands[0]["brand"] == "hubspot"
    with pytest.raises(ReplayMiss):
        await eng.run(RunRequest("q", "SRC:x.com", 0))
```

- [ ] **Step 2:** `uv run pytest tests/test_pricing.py tests/test_engine.py -v`. Se espera FAIL.
- [ ] **Step 3:** Implementa:
  - **`ClaudeEngine.run`:** porta `ask()` de `spike-dia1/prueba.py`.
    - Sigue `pause_turn` hasta 4 turnos. Al continuar, los mensajes son la pregunta del usuario seguida de `{"role": "assistant", "content": msg.content}`.
    - Si no hay búsqueda, no manda `tools`.
    - Si hay bloqueos, el campo `blocked_domains` lleva `list(req.blocked)`; si no hay, el campo no va.
  - **`ReplayEngine`:** indexa por `(query, arm_code)` con la lista ordenada por `idx`. Devuelve `lista[idx % len(lista)]`.
- [ ] **Step 4:** Las pruebas deben dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Motor: Claude con búsqueda (max_tokens 4096) y repetición desde JSONL`.

---

### Task 6: Extracción de marcas (`app/extract.py`, `scripts/eval_extraction.py`)

**Files:**
- Create: `app/extract.py`, `scripts/eval_extraction.py`
- Test: `tests/test_extract.py`

**Interfaces:**
- Consumes: `fake_client` y `fake_message` de `tests/fakes.py`.
- Produces:
  - `LABELS = ("recommended", "conditional", "not_recommended")`.
  - `@dataclass(frozen=True) class BrandLabel: brand: str; raw: str; label: str; rank: int`, con `to_json() -> dict`.
  - `normalize_brand(name: str) -> str`. Se porta de `norm_brand`, con la misma lista `GENERIC`.
  - `AliasMap(groups: dict[str, Iterable[str]] | None = None)`:
    - `canonical(name) -> str`, que devuelve la forma normalizada del nombre canónico, o la del propio nombre si no tiene alias;
    - `AliasMap.for_experiment(brand: str | None, brand_aliases: list[str], competitors: list[str])`. Cada competidor se escribe `"Name|alias1|alias2"`.
  - `ClaudeExtractor(client, *, model)`, con `async extract(query, text) -> tuple[list[BrandLabel], float]`.
  - `NullExtractor`: su `extract` lanza `RuntimeError("no brands in replay record")`.
  - `make_extractor(settings)`. En `live` devuelve un `ClaudeExtractor` con `anthropic.AsyncAnthropic(api_key=..., max_retries=6)`; en `replay`, un `NullExtractor`.
  - `recommended_brands(brands: list[dict], aliases: AliasMap) -> set[str]`. Devuelve las formas canónicas cuyo `label == "recommended"`.
  - `BRAND_TOOL`: la herramienta `record_brands`. Recibe `brands: [{brand: str, label: enum LABELS, rank: int}]`.
  - `EXTRACT_PROMPT`: la pregunta, la respuesta entre etiquetas `<answer>` y las reglas de la tabla 7.3 del diseño en inglés (recomendada, condicional, no recomendada, y "X en 'alternatives to X'" cuenta como no recomendada).
  - En `scripts/eval_extraction.py`:
    - `prf(gold: set[tuple[str, str]], pred: set[tuple[str, str]]) -> tuple[float, float, float]`;
    - `main()` 💲 (≈ 0.05 USD): corre el extractor sobre `muestra.csv`, guarda `data/labels/predicciones.jsonl`, imprime P/R/F1 y las diferencias. Compara pares `(run_key, normalize_brand(brand))` con etiqueta recomendada.

- [ ] **Step 1: Escribe las pruebas**

```python
import pytest
from app.extract import AliasMap, ClaudeExtractor, normalize_brand, recommended_brands
from scripts.eval_extraction import prf
from tests.fakes import B, fake_client, fake_message

@pytest.mark.parametrize("raw,norm", [("HubSpot CRM", "hubspot"), ("monday.com", "monday"),
    ("Zoho CRM (free plan)", "zoho"), ("1Password", "1password"),
    ("Bitwarden Password Manager", "bitwarden"), ("  Pipedrive  ", "pipedrive")])
def test_normalize_brand(raw, norm):
    assert normalize_brand(raw) == norm

def test_alias_map():
    a = AliasMap.for_experiment("monday", ["Monday Sales CRM", "monday CRM"], ["HubSpot|HubSpot Sales Hub"])
    assert a.canonical("Monday Sales CRM") == "monday"
    assert a.canonical("HubSpot Sales Hub") == "hubspot"
    assert a.canonical("Pipedrive") == "pipedrive"

async def test_extract_sorts_dedupes_and_validates_labels():
    use = B(type="tool_use", input={"brands": [
        {"brand": "Pipedrive", "label": "recommended", "rank": 2},
        {"brand": "HubSpot CRM", "label": "recommended", "rank": 1},
        {"brand": "hubspot", "label": "recommended", "rank": 3},
        {"brand": "Salesforce", "label": "conditional", "rank": 4},
        {"brand": "X", "label": "weird", "rank": 5}]})
    client = fake_client([fake_message([use], "tool_use")])
    labels, cost = await ClaudeExtractor(client, model="claude-haiku-5-5").extract("best crm?", "...")
    assert [(l.brand, l.label) for l in labels] == [("hubspot", "recommended"), ("pipedrive", "recommended"),
                                                   ("salesforce", "conditional"), ("x", "not_recommended")]
    assert client.messages.calls[0]["tool_choice"] == {"type": "tool", "name": "record_brands"}
    assert cost > 0

async def test_empty_text_costs_nothing():
    assert await ClaudeExtractor(fake_client([]), model="m").extract("q", "   ") == ([], 0.0)

def test_recommended_brands_uses_aliases_and_ignores_conditional():
    a = AliasMap.for_experiment("monday", ["monday CRM"], [])
    brands = [{"brand": "monday crm", "label": "recommended", "rank": 1},
              {"brand": "salesforce", "label": "conditional", "rank": 2}]
    assert recommended_brands(brands, a) == {"monday"}

def test_prf():
    assert prf({("k1", "hubspot"), ("k1", "zoho")}, {("k1", "hubspot"), ("k1", "pipedrive")}) == (0.5, 0.5, 0.5)
```

- [ ] **Step 2:** Se espera FAIL.
- [ ] **Step 3:** Implementa:
  - **Etiquetas:** una etiqueta desconocida se vuelve `"not_recommended"`, que es la opción conservadora.
  - **Duplicados:** se ordena por `rank` y se queda la primera aparición de cada marca normalizada.
  - **`max_tokens`:** 1,000 en la extracción.
  - **Costo:** se calcula con `usage_cost(usage_from_sdk(msg.usage))`.
- [ ] **Step 4:** Las pruebas deben dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Extracción: etiquetas recomendada/condicional/no y tabla de alias`.
- [ ] **Step 6 💲, cuando Emiliano entregue sus etiquetas:** con el OK de André, corre `uv run python -m scripts.eval_extraction`. Se espera F1 ≥ 0.9. Si sale más bajo, ajusta `EXTRACT_PROMPT` y vuelve a medir. El estudio (Task 16) no corre hasta pasar esta prueba.

---

### Task 7: Brazos del experimento (`app/arms.py`)

**Files:** Create `app/arms.py`. Test: `tests/test_arms.py`.

**Interfaces:**
- Consumes: `Source`, `block_entries` y `registrable_domain` (Task 3).
- Produces:
  - `KINDS = ("baseline", "no_search", "source", "dose", "placebo", "placebo_dose")`.
  - `@dataclass(frozen=True) class ArmSpec: code: str; kind: str; blocked: tuple[str, ...]; target: str | None; dose: int | None; search: bool; n: int`.
  - `baseline_arms(n_b0, n_sb) -> list[ArmSpec]`. Devuelve:
    - `B0`, de tipo `baseline`, con `dose=0` y `search=True`;
    - `SB`, de tipo `no_search`, con `search=False`.
  - `domain_frequency(b0_domains: list[set[str]]) -> list[tuple[str, int]]`. Ordena por frecuencia descendente y desempata por dominio ascendente.
  - `intervention_arms(*, sources, b0_domains, pool, seed, n_arm, doses=(2, 4, 8, 16), n_placebos=2, placebo_dose=16, study_top=5) -> tuple[list[ArmSpec], list[str]]`. Devuelve los brazos y las notas. Arma, en este orden:
    1. **Brazos `SRC:`:** uno por fuente, en el orden en que llegaron. Si `sources` viene vacío, toma los `study_top` dominios más frecuentes en B0.
    2. **Brazos `D{k}`:** cada uno bloquea los k dominios más frecuentes de B0. Si B0 tiene menos de k dominios, se omite y se agrega la nota `"D{k} skipped: only {m} domains retrieved in baseline"`.
    3. **Brazos `PL:{dominio}`:** son `n_placebos`. Los candidatos se sacan de `pool` y se quitan los que aparecieron en B0, los hosts de las fuentes y sus dominios registrables. Se ordenan y se eligen con `random.Random(seed).sample`.
    4. **Brazo `P{m}`:** usa los siguientes `placebo_dose` candidatos que no se usaron en `PL:`. Si no queda ninguno, se omite y se agrega una nota.
  - **Textos exactos de las notas:**
    - `"only {m} placebo domains available for PL arms"`
    - `"P{placebo_dose} reduced to P{m}: only {m} placebo domains left"`
    - `"P{placebo_dose} skipped: no placebo domains left"`

- [ ] **Step 1: Escribe las pruebas**

```python
from app.arms import baseline_arms, domain_frequency, intervention_arms
from app.domains import Source

def _b0():
    return [{"g2.com", "reddit.com", "capterra.com"}] * 10 + [{"g2.com", "zapier.com"}] * 5

POOL = [f"p{i}.com" for i in range(30)]

def test_baseline_arms():
    b0, sb = baseline_arms(60, 20)
    assert (b0.code, b0.kind, b0.n, b0.dose, b0.search) == ("B0", "baseline", 60, 0, True)
    assert (sb.code, sb.kind, sb.n, sb.search) == ("SB", "no_search", 20, False)

def test_domain_frequency_order():
    assert domain_frequency(_b0()) == [("g2.com", 15), ("capterra.com", 10), ("reddit.com", 10), ("zapier.com", 5)]

def test_client_sources_doses_and_placebos():
    arms, notes = intervention_arms(sources=[Source("g2.com"), Source("g2.com", "categories/crm")],
                                    b0_domains=_b0(), pool=POOL, seed="q", n_arm=30)
    assert [a.code for a in arms if a.kind == "source"] == ["SRC:g2.com", "SRC:g2.com/categories/crm"]
    assert arms[1].blocked == ("g2.com/categories/crm", "www.g2.com/categories/crm")
    assert [a.code for a in arms if a.kind == "dose"] == ["D2", "D4"]
    assert any(n.startswith("D8 skipped") for n in notes) and any(n.startswith("D16 skipped") for n in notes)
    d4 = next(a for a in arms if a.code == "D4")
    assert d4.blocked == ("g2.com", "www.g2.com", "capterra.com", "www.capterra.com",
                          "reddit.com", "www.reddit.com", "zapier.com", "www.zapier.com")
    pl = [a for a in arms if a.kind == "placebo"]
    p16 = next(a for a in arms if a.kind == "placebo_dose")
    assert len(pl) == 2 and p16.code == "P16" and len(p16.blocked) == 32
    assert not ({a.target for a in pl} & {"g2.com", "reddit.com", "capterra.com", "zapier.com"})
    assert all(a.n == 30 for a in arms)

def test_study_mode_is_deterministic_and_uses_top5():
    a1, _ = intervention_arms(sources=[], b0_domains=_b0(), pool=POOL, seed="q", n_arm=30)
    a2, _ = intervention_arms(sources=[], b0_domains=_b0(), pool=POOL, seed="q", n_arm=30)
    assert a1 == a2
    assert [a.code for a in a1 if a.kind == "source"] == ["SRC:g2.com", "SRC:capterra.com", "SRC:reddit.com", "SRC:zapier.com"]

def test_small_pool_is_reported():
    arms, notes = intervention_arms(sources=[], b0_domains=_b0(), pool=["a.com", "b.com", "c.com"], seed="q", n_arm=30)
    assert [a.code for a in arms if a.kind == "placebo_dose"] == ["P1"]
    assert any("placebo" in n for n in notes)
```

- [ ] **Step 2:** Se espera FAIL.
- [ ] **Step 3:** Implementa según las reglas de arriba. Los dominios de `D{k}`, `PL:` y `P{m}` se expanden con `block_entries(Source(d))`.
- [ ] **Step 4:** Las pruebas deben dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Brazos: fuentes del cliente, dosis, placebos y modo estudio`.

---

### Task 8: Esquema y almacenamiento (`app/schema.sql`, `app/store.py`)

**Files:**
- Create: `app/schema.sql`, `app/store.py`
- Test: `tests/test_store.py`; agrega los fixtures `store` y `exp` a `tests/conftest.py`

**Interfaces:**
- Consumes: `ArmSpec` (Task 7) y `RunResult` (Task 5).
- **Tablas de `schema.sql`:** todas con `CREATE … IF NOT EXISTS`.
  - **`experiment`:**
    - `id BIGSERIAL`
    - `public_token TEXT UNIQUE NOT NULL`
    - `query TEXT NOT NULL`
    - `brand TEXT`: NULL quiere decir modo estudio
    - `brand_aliases JSONB`, `competitors JSONB`, `sources JSONB` y `notes JSONB`, todas con valor por omisión `[]`
    - `status TEXT`, con `CHECK` en `queued|running|done|error|paused_budget` y valor por omisión `queued`
    - `phase TEXT`
    - `engine_mode`, `model` y `tool_version`, de tipo `TEXT NOT NULL`
    - `est_cost_usd NUMERIC(10,4)`
    - `is_public BOOLEAN DEFAULT FALSE`
    - `report JSONB`, `error TEXT`, `created_at TIMESTAMPTZ DEFAULT now()` y `finished_at TIMESTAMPTZ`
  - **`arm`:**
    - `id`
    - `experiment_id`, con FK `ON DELETE CASCADE`
    - `code`, `kind`, `blocked JSONB`, `target`, `dose`, `search` y `n_planned`
    - `UNIQUE (experiment_id, code)`
  - **`run`:**
    - `key TEXT PRIMARY KEY`, con el formato `"{experiment_id}|{code}|{idx}"`
    - `experiment_id`, `arm_id`, `idx`
    - `status`, con `CHECK` en `pending|ok|error`
    - `attempts INT DEFAULT 0`
    - `text`, `results JSONB`, `cited JSONB`, `brands JSONB`
    - `input_tokens`, `output_tokens`, `searches`
    - `cost_usd NUMERIC(12,6)`: incluye la extracción
    - `stop_reason`, `search_errors JSONB`, `error` y `finished_at`
    - índices en `(experiment_id, status)` y en `(finished_at)`
  - **`domain_pool`:** `domain PK`, `times_seen` y `last_seen`.
  - **`waitlist`:** `id`, `email UNIQUE`, `company`, `consent_text`, `consent_at` y `ip_hash`.
- **Produces:** `class Store` (todos sus métodos son `async`; las filas se devuelven como `dict` y los `NUMERIC` como `float`).
  - **Conexión y esquema:**
    - `Store.open(dsn) -> Store` y `close()`
    - `apply_schema()`
  - **Experimentos:**
    - `create_experiment(*, query, brand, brand_aliases, competitors, sources, engine_mode, model, tool_version, est_cost_usd) -> tuple[int, str]`. El token se genera con `secrets.token_urlsafe(16)`.
    - `get_experiment(id)`, `get_experiment_by_token(token)` y `list_experiments(limit=50)`
    - `resumable_experiment_ids() -> list[int]`: los que tienen status `queued` o `running`
    - `set_status(id, status, *, phase=None, error=None)`: con `done` o `error` fija `finished_at`
    - `set_brand(id, brand)` y `add_notes(id, notes)`
  - **Brazos y corridas:**
    - `ensure_arms(id, specs)`: inserta los brazos y sus corridas pendientes con `ON CONFLICT DO NOTHING`
    - `pending_runs(id, kinds, max_attempts=2) -> list[dict]`: corridas en `pending`, o en `error` con `attempts < max_attempts`, con las llaves `key, idx, code, kind, blocked, search`
    - `finish_run(key, result, brands, extract_cost)` y `fail_run(key, error)`: esta última incrementa `attempts`
    - `runs(id) -> list[dict]`: con las llaves `key, idx, status, code, kind, target, dose, blocked, search, text, results, cited, brands, searches, stop_reason, cost_usd, error`
    - `progress(id) -> {"planned", "ok", "error", "cost_usd"}`
  - **Gasto:** `spent_since(dt) -> float` y `spent_experiment(id) -> float`.
  - **Pila de dominios:** `add_to_pool(domains)` y `pool() -> list[str]`, ordenada.
  - **Reportes:** `save_report(id, report)`, `set_public(id, bool)` y `public_experiments() -> list[dict]` (los que están `done` y son públicos).
  - **Lista de espera:** `add_waitlist(*, email, company, consent_text, ip_hash) -> bool`. Devuelve `False` si el correo ya estaba.
  - **Candado:** `try_lock(id)`, un administrador de contexto asíncrono que devuelve `bool`. Usa `pg_try_advisory_lock` sobre una conexión propia y la suelta al salir.
- **Fixtures de `conftest.py`:**
  - `store` se conecta a `TEST_DATABASE_URL` (por omisión `postgresql://app:app@localhost:5432/app_test`). Si la base no existe, la crea conectándose a `postgres`. Luego ejecuta `DROP SCHEMA public CASCADE; CREATE SCHEMA public;` y `apply_schema()`. Si no hay Postgres, llama a `pytest.skip("docker compose up -d db")`.
  - `exp` crea un experimento de prueba y devuelve su id.

- [ ] **Step 1: Escribe las pruebas** (todas con `pytestmark = pytest.mark.db`)

```python
import pytest
from datetime import datetime, timedelta, timezone
from app.arms import baseline_arms
from app.engine import RunResult
from app.pricing import Usage
pytestmark = pytest.mark.db

def _result(cost=0.0152):
    return RunResult(text="t", results=[{"url": "https://g2.com/x", "domain": "g2.com"}], cited=[],
                     usage=Usage(1000, 100, 1), cost_usd=cost, stop_reason="end_turn")

async def test_experiment_roundtrip(store):
    eid, tok = await store.create_experiment(query="best crm?", brand="monday", brand_aliases=["monday.com"],
        competitors=["HubSpot"], sources=["g2.com"], engine_mode="replay", model="m", tool_version="t", est_cost_usd=9.417)
    e = await store.get_experiment(eid)
    assert e["status"] == "queued" and e["sources"] == ["g2.com"] and len(tok) >= 20
    assert (await store.get_experiment_by_token(tok))["id"] == eid
    assert eid in await store.resumable_experiment_ids()

async def test_ensure_arms_is_idempotent(store, exp):
    specs = baseline_arms(3, 2)
    await store.ensure_arms(exp, specs)
    await store.ensure_arms(exp, specs)
    assert (await store.progress(exp))["planned"] == 5
    assert {r["key"] for r in await store.pending_runs(exp, {"baseline"})} == {f"{exp}|B0|{i}" for i in range(3)}

async def test_finish_fail_and_spend(store, exp):
    await store.ensure_arms(exp, baseline_arms(3, 2))
    await store.finish_run(f"{exp}|B0|0", _result(), [{"brand": "hubspot", "label": "recommended", "rank": 1}], 0.0002)
    await store.fail_run(f"{exp}|B0|1", "boom")
    await store.fail_run(f"{exp}|B0|1", "boom")
    pending = {r["key"] for r in await store.pending_runs(exp, {"baseline"})}
    assert pending == {f"{exp}|B0|2"}
    assert await store.spent_experiment(exp) == pytest.approx(0.0154)
    assert await store.spent_since(datetime.now(timezone.utc) - timedelta(hours=1)) == pytest.approx(0.0154)
    p = await store.progress(exp)
    assert (p["ok"], p["error"]) == (1, 1)

async def test_pool_waitlist_and_lock(store, exp):
    await store.add_to_pool(["b.com", "a.com", "a.com"])
    assert await store.pool() == ["a.com", "b.com"]
    assert await store.add_waitlist(email="x@y.com", company=None, consent_text="ok", ip_hash=None) is True
    assert await store.add_waitlist(email="x@y.com", company=None, consent_text="ok", ip_hash=None) is False
    async with store.try_lock(exp) as got:
        assert got is True
        async with store.try_lock(exp) as again:
            assert again is False
```

- [ ] **Step 2:** `docker compose up -d db` y luego `uv run pytest tests/test_store.py -v`. Se espera FAIL.
- [ ] **Step 3:** Implementa con `psycopg_pool.AsyncConnectionPool`, `row_factory=dict_row` y `psycopg.types.json.Jsonb` para los parámetros JSONB. En el SQL, los `NUMERIC` se convierten con `::float8`.
- [ ] **Step 4:** Las pruebas deben dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Base de datos: esquema y Store con SQL directo`.

---

### Task 9: Reporte (`app/report.py`)

**Files:** Create `app/report.py`. Test: `tests/test_report.py`.

**Interfaces:**
- Consumes: `stats` (Task 4), `is_blocked`, `normalize_source` y `registrable_domain` (Task 3), `AliasMap` y `recommended_brands` (Task 6), `domain_frequency` (Task 7), y las filas de `Store.runs` (Task 8).
- **Produces:**
  - `LABEL_MOVES = "Moves your rate"`, `LABEL_POSSIBLE = "Possible effect"` y `LABEL_NONE = "No detectable effect at this sample size"`.
  - `pct(x: float) -> str`. Redondea la mitad hacia arriba: `math.floor(x*100 + 0.5 + 1e-9)`; por ejemplo, `0.825 → "83%"`.
  - `build_report(exp: dict, runs: list[dict], *, aliases: AliasMap) -> dict`. Solo usa las corridas con `status == "ok"` para las tasas. Devuelve exactamente estas llaves:
    - **Encabezado:** `query`, `brand`, `mode` (`"client"` si hay fuentes; `"study"` si no), `model`, `tool_version`, `date` (ISO), `n_runs`, `notes`, y `brand_absent` (la tasa de la marca en B0 es 0).
    - **`brands`:** `[{brand, is_client, is_leader, b0: {k, n, rate, lo, hi}, sb: {…}}]`. Incluye la marca, los competidores y el líder, y se ordena por tasa en B0, de mayor a menor.
    - **`sources`:** `[{source, freq_rank, retrieved_in_b0, n, rate, lo, hi, diff, diff_lo, diff_hi, p, q, label, leak_rate}]`.
      - `diff` es la tasa en `SRC:` menos la tasa en B0.
      - BH se calcula sobre las fuentes.
      - Se ordena por `q` ascendente y luego por `diff` ascendente.
      - `freq_rank` es el lugar de `registrable_domain(host)` en `domain_frequency(B0)`, o `None` si la fuente no aparece en B0.
    - **`placebos`:** `[{arm, n, rate, diff, diff_lo, diff_hi, leak_rate}]`.
    - **`dose`:** `{doses, series: [{brand, role: "client"|"leader", points: [{dose, k, n, rate, lo, hi}], trend_z, trend_p, trend_q}]}`. Si la marca es el líder, hay una sola serie.
    - **`freq_vs_causal`:** `{spearman, top_causal, top_causal_freq_rank}`.
      - El Spearman se calcula entre `-freq_rank` y `|diff|`, solo con las fuentes recuperadas en B0, y solo si hay al menos 3; si no, es `None`.
      - `top_causal` es la fuente con mayor `|diff|` entre las que tienen `q < 0.10`.
    - **`quality`:** `{search_rate, leak_rate_max, error_rate, truncated_rate, cost_usd, alerts: [str]}`.
      - Hay alerta si las fugas pasan de 0.02 (el texto nombra el brazo) o si las respuestas cortadas pasan de 0.05 (el texto incluye "truncated").
      - `search_rate` se calcula solo con los brazos que tienen búsqueda.

- [ ] **Step 1: Escribe las pruebas.** Los valores esperados se calcularon el 9 de diciembre con las fórmulas de la Task 4.

```python
from datetime import datetime, timezone
import pytest
from app.extract import AliasMap
from app.report import LABEL_MOVES, LABEL_NONE, LABEL_POSSIBLE, build_report, pct

def run(code, kind, i, brands, domains=(), target=None, dose=None, search=True, stop="end_turn", blocked=()):
    return {"key": f"1|{code}|{i}", "status": "ok", "code": code, "kind": kind, "target": target, "dose": dose,
            "search": search, "blocked": list(blocked), "text": "t", "cited": [],
            "results": [{"url": f"https://{d}/x", "domain": d} for d in domains],
            "brands": [{"brand": b, "label": "recommended", "rank": j + 1} for j, b in enumerate(brands)],
            "searches": 1 if search else 0, "stop_reason": stop, "cost_usd": 0.0165}

def scenario():
    rs = []
    for i in range(40):   # B0: monday 33/40, hubspot 38/40; g2 en 30 corridas, reddit 20, capterra 10, zapier 5
        doms = [d for d, m in (("g2.com", 30), ("reddit.com", 20), ("capterra.com", 10), ("zapier.com", 5)) if i < m]
        rs.append(run("B0", "baseline", i, (["hubspot"] if i < 38 else []) + (["monday"] if i < 33 else []), doms, dose=0))
    for i in range(20):
        rs.append(run("SB", "no_search", i, (["hubspot"] if i < 18 else []) + (["monday"] if i < 2 else []), search=False))
    for src, k in (("g2.com", 4), ("capterra.com", 19), ("reddit.com", 24), ("nobody.example", 25)):
        for i in range(30):
            rs.append(run(f"SRC:{src}", "source", i, ["monday"] if i < k else [], target=src, blocked=[src, f"www.{src}"]))
    for code, kind, k in (("PL:placebo-a.com", "placebo", 25), ("P16", "placebo_dose", 24)):
        for i in range(30):
            rs.append(run(code, kind, i, ["monday"] if i < k else []))
    for dose, (kh, km) in zip((2, 4, 8, 16), ((30, 25), (28, 15), (25, 10), (20, 5))):
        for i in range(30):
            rs.append(run(f"D{dose}", "dose", i, (["hubspot"] if i < kh else []) + (["monday"] if i < km else []), dose=dose))
    return rs

EXP = {"query": "best crm for agencies?", "brand": "monday", "competitors": ["HubSpot"],
       "sources": ["g2.com", "capterra.com", "reddit.com", "nobody.example"], "notes": [],
       "model": "claude-haiku-5-5", "tool_version": "web_search_20260318",
       "created_at": datetime(2026, 12, 12, tzinfo=timezone.utc)}
AL = AliasMap.for_experiment("monday", [], ["HubSpot"])

def test_source_effects_labels_and_ranks():
    r = build_report(EXP, scenario(), aliases=AL)
    s = {x["source"]: x for x in r["sources"]}
    assert s["g2.com"]["diff"] == pytest.approx(-0.6917, abs=1e-4)
    assert (s["g2.com"]["diff_lo"], s["g2.com"]["diff_hi"]) == pytest.approx((-0.8104, -0.4735), abs=1e-4)
    assert s["g2.com"]["label"] == LABEL_MOVES
    assert s["capterra.com"]["q"] == pytest.approx(0.1960, abs=1e-3) and s["capterra.com"]["label"] == LABEL_POSSIBLE
    assert s["reddit.com"]["label"] == s["nobody.example"]["label"] == LABEL_NONE
    assert [s[k]["freq_rank"] for k in ("g2.com", "reddit.com", "capterra.com", "nobody.example")] == [1, 2, 3, None]
    assert r["sources"][0]["source"] == "g2.com" and r["mode"] == "client"

def test_brands_and_leader():
    r = build_report(EXP, scenario(), aliases=AL)
    b = {x["brand"]: x for x in r["brands"]}
    assert b["hubspot"]["is_leader"] and b["monday"]["is_client"]
    assert (b["monday"]["b0"]["lo"], b["monday"]["b0"]["hi"]) == pytest.approx((0.6805, 0.9125), abs=1e-4)
    assert b["monday"]["sb"]["rate"] == pytest.approx(0.1)
    assert pct(b["monday"]["b0"]["rate"]) == "83%"

def test_dose_curve_trend():
    series = {x["brand"]: x for x in build_report(EXP, scenario(), aliases=AL)["dose"]["series"]}
    assert series["monday"]["trend_p"] == pytest.approx(2.793e-10, rel=1e-2)
    assert series["hubspot"]["trend_p"] == pytest.approx(1.293e-5, rel=1e-2)
    assert [p["dose"] for p in series["monday"]["points"]] == [0, 2, 4, 8, 16]

def test_freq_vs_causal_placebos_quality():
    r = build_report(EXP, scenario(), aliases=AL)
    assert r["freq_vs_causal"] == {"spearman": pytest.approx(0.5), "top_causal": "g2.com", "top_causal_freq_rank": 1}
    pl = {p["arm"]: p for p in r["placebos"]}
    assert pl["PL:placebo-a.com"]["diff"] == pytest.approx(0.0083, abs=1e-4)
    assert pl["P16"]["diff"] == pytest.approx(-0.025, abs=1e-4)
    assert r["quality"]["alerts"] == [] and r["quality"]["search_rate"] == 1.0

def test_leak_and_truncation_alerts():
    rs = scenario()
    leaky = next(x for x in rs if x["code"] == "SRC:g2.com")
    leaky["results"] = [{"url": "https://www.g2.com/categories/crm", "domain": "g2.com"}]
    for x in [x for x in rs if x["code"] == "B0"]:   # 40 de 360 corridas = 11 % > 5 %
        x["stop_reason"] = "max_tokens"
    alerts = build_report(EXP, rs, aliases=AL)["quality"]["alerts"]
    assert any("SRC:g2.com" in a for a in alerts) and any("truncated" in a for a in alerts)

def test_brand_absent_in_baseline():
    exp = {**EXP, "brand": "pipedrive"}
    r = build_report(exp, scenario(), aliases=AliasMap.for_experiment("pipedrive", [], ["HubSpot"]))
    assert r["brand_absent"] is True
```

- [ ] **Step 2:** Se espera FAIL.
- [ ] **Step 3:** Implementa `build_report` como funciones pequeñas: `_rates`, `_sources`, `_placebos`, `_dose`, `_freq_vs_causal` y `_quality`. La fuga de un brazo es la proporción de sus corridas que tienen algún resultado con `is_blocked(url, arm.blocked)`.
- [ ] **Step 4:** Las pruebas deben dar PASS.
- [ ] **Step 5:** Commit con el mensaje `Reporte: efectos por fuente, placebos, curva de dosis y calidad`.

---

### Task 10: Límite de tasa y pipeline (`app/limiter.py`, `app/pipeline.py`)

**Files:**
- Create: `app/limiter.py`, `app/pipeline.py`
- Test: `tests/test_limiter.py`, `tests/test_pipeline.py`

**Interfaces:**
- Consumes: las Tasks 3 a 9.
- **Produces:**
  - `NoopLimiter`, con `async acquire()`.
  - `RedisWindowLimiter(redis, per_minute, *, key="rl:runs", clock=time.time, sleep=asyncio.sleep)`, con `async acquire()`. Usa una ventana fija por minuto: `INCR` sobre `{key}:{minuto}` y `EXPIRE` de 120 s. Si se pasa del límite, duerme hasta el siguiente minuto y vuelve a intentar.
  - `run_experiment(exp_id, *, store, engine, extractor, limiter, settings) -> str`. Devuelve el estado final: `done`, `error` o `paused_budget`.
- **Flujo de `run_experiment`:**
  1. Si el experimento ya está `done`, devuelve `"done"` sin llamar al motor.
  2. Cambia el estado a `running`, fase `baseline`. Aplica `ensure_arms(baseline_arms(settings.n_b0, settings.n_sb))` y ejecuta los tipos `{"baseline", "no_search"}`.
  3. **Si `brand` es NULL (modo estudio):** la marca pasa a ser la más recomendada en B0, con empates resueltos alfabéticamente. Si B0 no recomienda ninguna marca, el experimento termina en `error` con el mensaje `no brands recommended in baseline`.
  4. **Fase `interventions`:**
     - `add_to_pool` con los dominios de B0;
     - `intervention_arms` con:
       - `sources = [normalize_source(s) for s in exp["sources"]]`;
       - `pool = await store.pool()`;
       - `seed = exp["query"]`;
       - `n_arm = settings.n_arm`;
     - `ensure_arms` y `add_notes`;
     - se ejecutan los demás tipos.
  5. **Fase `report`:**
     - `build_report(exp, await store.runs(id), aliases=AliasMap.for_experiment(...))`;
     - `save_report`;
     - el estado pasa a `done`.
- **Cómo se ejecuta cada fase:**
  - **Orden y concurrencia:** `pending_runs` se baraja con `random.Random(f"{exp_id}:{fase}")` y se usa `asyncio.Semaphore(settings.max_concurrency)`.
  - **Tope de gasto:** antes de cada corrida se revisa con acumuladores locales que parten de `spent_since(medianoche UTC)` y `spent_experiment`. Si `gastado_hoy + 0.0165 > max_daily_usd` o `gastado_exp + 0.0165 > max_experiment_usd`, no se lanzan más corridas y el experimento termina en `paused_budget`.
  - **Cada corrida:**
    - `await limiter.acquire()`;
    - `engine.run(RunRequest(query, code, idx, tuple(blocked), search))`;
    - si `result.brands` es `None`, se llama `extractor.extract`;
    - se guarda con `finish_run`.
  - **Errores:**
    - con `ReplayMiss` se llama `fail_run(key, "not in replay recording")`;
    - con cualquier otra excepción, `fail_run(key, f"{type(e).__name__}: {e}"[:300])`;
    - si más del 20 % de las corridas planeadas de la fase falla, el experimento termina en `error` con el mensaje `"{m} of {n} failed runs in {fase}"`.

- [ ] **Step 1: Escribe las pruebas**

```python
# tests/test_limiter.py
from app.limiter import RedisWindowLimiter

class FakeRedis:
    def __init__(self): self.d = {}
    async def incr(self, k): self.d[k] = self.d.get(k, 0) + 1; return self.d[k]
    async def expire(self, k, s): pass

async def test_window_limiter_sleeps_when_full():
    t = [120.0]; slept = []
    async def sleep(s): slept.append(s); t[0] += s
    lim = RedisWindowLimiter(FakeRedis(), 2, clock=lambda: t[0], sleep=sleep)
    for _ in range(3):
        await lim.acquire()
    assert len(slept) == 1 and 59 < slept[0] <= 61

# tests/test_pipeline.py
import pytest
from app.config import Settings
from app.engine import RunResult
from app.limiter import NoopLimiter
from app.pipeline import run_experiment
from app.pricing import Usage
pytestmark = pytest.mark.db

class ScriptedEngine:
    """Devuelve marcas ya extraídas: no hace falta extractor."""
    def __init__(self, brands_for, fail_codes=()):
        self.brands_for, self.fail_codes, self.calls = brands_for, set(fail_codes), []
    async def run(self, req):
        self.calls.append((req.arm_code, req.idx))
        if req.arm_code in self.fail_codes:
            raise RuntimeError("boom")
        doms = ["g2.com", "reddit.com", "capterra.com"] if req.arm_code == "B0" else []
        return RunResult(text="t", results=[{"url": f"https://{d}/", "domain": d, "search": 0, "pos": 0, "title": ""} for d in doms],
                         cited=[], usage=Usage(1000, 100, int(req.search)), cost_usd=0.01 if req.search else 0.0005,
                         stop_reason="end_turn",
                         brands=[{"brand": b, "raw": b, "label": "recommended", "rank": i + 1}
                                 for i, b in enumerate(self.brands_for(req.arm_code, req.idx))])

class NeverExtractor:
    async def extract(self, q, t): raise AssertionError("no debe llamarse")

def S(**kw):
    base = dict(n_b0=10, n_sb=4, n_arm=5, max_concurrency=4, max_daily_usd=100.0, max_experiment_usd=100.0)
    return Settings(_env_file=None, **{**base, **kw})

async def _new(store, brand="monday", sources=("g2.com",)):
    eid, _ = await store.create_experiment(query="q", brand=brand, brand_aliases=[], competitors=[],
        sources=list(sources), engine_mode="replay", model="m", tool_version="t", est_cost_usd=1)
    await store.add_to_pool([f"p{i}.com" for i in range(20)])
    return eid

def _brands(code, i):
    return [] if code == "SRC:g2.com" else ["hubspot", "monday"]

async def test_full_experiment_and_resume_is_idempotent(store):
    eid = await _new(store); eng = ScriptedEngine(_brands)
    kw = dict(store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    assert await run_experiment(eid, **kw) == "done"
    report = (await store.get_experiment(eid))["report"]
    assert {s["source"]: s for s in report["sources"]}["g2.com"]["diff"] == pytest.approx(-1.0)
    n = len(eng.calls)
    assert n == len(set(eng.calls)) == (await store.progress(eid))["ok"]
    assert await run_experiment(eid, **kw) == "done" and len(eng.calls) == n

async def test_budget_pause_then_resume_without_duplicates(store):
    eid = await _new(store); eng = ScriptedEngine(_brands)
    kw = dict(store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter())
    assert await run_experiment(eid, settings=S(max_experiment_usd=0.05), **kw) == "paused_budget"
    p = await store.progress(eid)
    assert p["ok"] < p["planned"]
    assert await run_experiment(eid, settings=S(), **kw) == "done"
    assert len(eng.calls) == len(set(eng.calls))

async def test_study_mode_picks_leader(store):
    eid = await _new(store, brand=None, sources=())
    eng = ScriptedEngine(lambda c, i: ["hubspot"] + (["monday"] if i % 2 else []))
    await run_experiment(eid, store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    e = await store.get_experiment(eid)
    assert e["brand"] == "hubspot" and e["report"]["mode"] == "study"

async def test_too_many_failures_mark_error(store):
    eid = await _new(store, sources=("g2.com", "reddit.com", "capterra.com"))
    eng = ScriptedEngine(_brands, fail_codes={"SRC:g2.com", "SRC:reddit.com", "SRC:capterra.com"})
    status = await run_experiment(eid, store=store, engine=eng, extractor=NeverExtractor(), limiter=NoopLimiter(), settings=S())
    e = await store.get_experiment(eid)
    assert status == "error" and "failed runs" in e["error"]
```

- [ ] **Step 2:** Se espera FAIL.
- [ ] **Step 3:** Implementa según el flujo de arriba.
- [ ] **Step 4:** `uv run pytest -v` debe dar PASS en toda la suite.
- [ ] **Step 5:** Commit con el mensaje `Pipeline: fases, topes de gasto, reanudación y límite de tasa`.

---

### Task 11: Worker (`app/worker.py`)

**Files:**
- Create: `app/worker.py`
- Modify: `compose.yaml`, para agregar el servicio `worker`
- Test: `tests/test_worker.py`

**Interfaces:**
- Consumes: `run_experiment`, `make_engine`, `make_extractor`, `RedisWindowLimiter` y `Store`.
- **Produces:**
  - `startup(ctx)`:
    - llena `ctx["settings"]`, `ctx["store"]` (con `apply_schema`), `ctx["engine"]`, `ctx["extractor"]` y `ctx["limiter"]` (este último sobre `ctx["redis"]`);
    - re-encola `resumable_experiment_ids()` con `_job_id=f"exp-{id}"`.
  - `shutdown(ctx)`.
  - `experiment_job(ctx, exp_id) -> str`. Con `async with store.try_lock(exp_id)`: si no obtiene el candado, devuelve `"busy"`; si lo obtiene, devuelve el resultado de `run_experiment`.
  - `WorkerSettings` con:
    - `functions=[experiment_job]`, `on_startup` y `on_shutdown`;
    - `redis_settings=RedisSettings.from_dsn(get_settings().redis_url)`;
    - `job_timeout=6*3600`, `max_jobs=1` y `keep_result=3600`.
- **Servicio `worker` en `compose.yaml`:** usa la misma imagen y el mismo `env_file` que `web`, con `command: ["arq", "app.worker.WorkerSettings"]`, `depends_on` con `db` sano y `redis`, y `mem_limit: 512m`.

- [ ] **Step 1: Escribe la prueba**

```python
from contextlib import asynccontextmanager
import app.worker as w

class LockStore:
    def __init__(self, free): self.free = free
    @asynccontextmanager
    async def try_lock(self, exp_id):
        yield self.free

async def test_job_skips_when_locked(monkeypatch):
    called = []
    async def fake_run(exp_id, **kw): called.append(exp_id); return "done"
    monkeypatch.setattr(w, "run_experiment", fake_run)
    base = {"settings": None, "engine": None, "extractor": None, "limiter": None}
    assert await w.experiment_job({**base, "store": LockStore(False)}, 7) == "busy" and called == []
    assert await w.experiment_job({**base, "store": LockStore(True)}, 7) == "done" and called == [7]
```

- [ ] **Step 2:** Se espera FAIL. Luego implementa.
- [ ] **Step 3:** La prueba debe dar PASS. Luego, `docker compose up -d --build` y `docker compose logs worker | grep -i "starting worker"` debe encontrar la línea.
- [ ] **Step 4:** Commit con el mensaje `Worker de arq con candado por experimento y reanudación al arrancar`.

---

### Task 12: Pruebas en vivo, pila de dominios y grabación de la demo 💲

**Files:**
- Create:
  - `scripts/seed_domain_pool.py`, `scripts/probe_path_blocking.py`, `scripts/launch.py`, `scripts/export_replay.py` y `scripts/import_reports.py`;
  - los datos `data/probes/path_blocking.json`, `data/replay/demo.jsonl` y `data/replay/demo.json`.
- Test: `tests/test_export_replay.py`

**Interfaces:**
- **`seed_domain_pool.py`:** pasa a `add_to_pool` los dominios de las corridas del día 1 (361).
- **`probe_path_blocking.py` 💲 (≈ 0.30 USD):**
  1. Con la pregunta q1 del día 1, hace 10 corridas en B0.
  2. Elige el prefijo de ruta más frecuente de su dominio más frecuente (el primer segmento del path).
  3. Hace 10 corridas que bloquean `block_entries(Source(dominio, prefijo))`.
  4. Escribe `{"entry", "leak_rate", "same_domain_other_paths_seen"}` en el JSON.
  - **Regla de decisión:** el bloqueo por ruta funciona si las fugas son ≤ 2 % y otras páginas del mismo dominio siguen apareciendo en al menos una corrida.
- **`launch.py`:** `--query`, `--brand`, `--aliases`, `--competitor` (se puede repetir) y `--source` (se puede repetir). Crea el experimento y lo encola. En `live` exige `--yes-spend`. Imprime el id y la URL del reporte.
- **`export_replay.py ID SALIDA.jsonl`:** escribe una línea por corrida `ok`, con el formato de la Task 5 y `brands` incluido. Además escribe `demo.json` con las entradas del experimento.
- **`import_reports.py ARCHIVO.json`:** inserta experimentos `done`, con su `report` e `is_public`, a partir de un volcado JSON. Sirve para llevar el estudio a la laptop sin internet y al VPS.

- [ ] **Step 1:** Escribe `test_export_replay_roundtrip` (con `pytest.mark.db`): crea un experimento con 2 corridas terminadas, lo exporta, y `ReplayEngine.from_jsonl` debe devolver el mismo `text` y las mismas `brands`.
- [ ] **Step 2:** La prueba debe dar FAIL, luego implementa y debe dar PASS. Commit con el mensaje `Scripts: sembrar dominios, lanzar, exportar e importar repeticiones`.
- [ ] **Step 3 💲:** con el OK de André, corre `uv run python -m scripts.probe_path_blocking`. Anota el resultado y la decisión en el diseño (19.5). Si el bloqueo por ruta no funciona, `parse_sources` rechaza las rutas con el mensaje `"Paths are not supported yet; use the domain"`, y la Task 3 agrega la prueba de ese mensaje.
- [ ] **Step 4 💲 (≈ 9.4 USD):** con el OK de André, `ENGINE_MODE=live docker compose up -d` y `docker compose exec web python -m scripts.launch --yes-spend …`. André elige la pregunta y las fuentes; la sugerencia es q1 de CRM para agencias, con monday como marca. Cuando termine: `export_replay` → `data/replay/demo.jsonl`.
- [ ] **Step 5:** Commit con el mensaje `Datos: prueba de bloqueo por ruta y grabación de la demo`.

---

### Task 13: Admin web

**Files:**
- Create: `app/web/security.py`, `app/web/templates/base.html`, `app/web/templates/admin/{login,list,new,detail,_progress,_estimate}.html`, `app/web/static/style.css`, `app/web/static/vendor/htmx.min.js` (la versión 2, descargada una vez, con su licencia)
- Modify: `app/web/main.py`
- Test: `tests/test_web_admin.py`

**Interfaces:**
- **Produces:**
  - `create_app(settings=None, *, store=None, queue=None, hits=None)`. Si `store` y `queue` vienen inyectados, el *lifespan* no crea conexiones.
  - `Queue`, un Protocol con `async enqueue_experiment(exp_id) -> None`. Lo implementan `ArqQueue(pool)`, con `_job_id=f"exp-{id}"`, y `MemoryQueue`, que guarda `.ids`.
  - `Hits`, un Protocol con `async hit(key, limit, window_s) -> bool`. Devuelve `False` si se pasó del límite. Lo implementan `RedisHits` y `MemoryHits`.
  - En `security.py`:
    - `require_admin(request)`, que redirige con 303 a `/admin/login`;
    - `csrf_token(request) -> str`;
    - `verify_csrf(request, token)`, que responde 403 si no coincide.
  - La sesión usa `SessionMiddleware(secret_key, https_only=environment=="prod", same_site="lax")`.
- **Rutas:**

  | Ruta | Qué hace |
  |---|---|
  | `GET /admin/login` | Formulario de acceso |
  | `POST /admin/login` | Compara con `secrets.compare_digest`. Responde 303 a `/admin`, 401 si la contraseña es incorrecta o 429 si hay más de 10 intentos por minuto desde la misma IP |
  | `POST /admin/logout` | Cierra la sesión |
  | `GET /admin` | Lista de experimentos |
  | `GET /admin/new` | Formulario. En modo `replay`, ofrece el botón "Load demo inputs", que llena el formulario con `data/replay/demo.json` |
  | `POST /admin/estimate` | Fragmento HTMX con las corridas y el costo según `estimate_experiment_cost` |
  | `POST /admin/experiments` | Valida, crea el experimento, lo encola y responde 303 a `/admin/experiments/{id}` |
  | `GET /admin/experiments/{id}` | Detalle. El fragmento `_progress` se actualiza con `hx-get …/progress` y `hx-trigger="every 3s"`, y deja de hacerlo cuando el estado es `done`, `error` o `paused_budget` |
  | `POST /admin/experiments/{id}/resume` | Pone el estado en `queued` y lo encola |
  | `POST /admin/experiments/{id}/publish` | Alterna `is_public` |
  | `GET /admin/experiments/{id}/runs.csv` | Columnas `key,arm,kind,idx,status,recommended,n_results,leak,searches,stop_reason,cost_usd` |

- **Validación del formulario** (todas responden 400 con el mensaje en la página):
  - la pregunta debe tener de 5 a 300 caracteres;
  - si se da la marca, debe tener de 1 a 80 caracteres;
  - el modo estudio requiere la marca **y** las fuentes vacías;
  - las fuentes pasan por `parse_sources`, con un máximo de 10;
  - en `live`, el costo estimado debe ser ≤ `max_experiment_usd`.
- **Pruebas:** usan `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` con el `store` real (marcado `db`), `MemoryQueue` y `MemoryHits`.

- [ ] **Step 1: Escribe las pruebas.** Necesitan los helpers `login(client)` y `csrf(client, path)`, que leen el campo oculto `csrf` del HTML.
  - `test_admin_requires_login`: `GET /admin` responde 303 a `/admin/login`.
  - `test_login_wrong_password_401_and_rate_limited`: el intento 11 dentro del minuto responde 429.
  - `test_create_experiment_enqueues`: un POST válido con `sources="g2.com\ncapterra.com"` responde 303. Luego `queue.ids == [id]` y el experimento guardado tiene `sources == ["g2.com", "capterra.com"]`.
  - `test_create_rejects_bad_input`: rechaza una fuente repetida (el mensaje nombra `g2.com`), 11 fuentes y una pregunta vacía.
  - `test_post_without_csrf_is_403`.
  - `test_progress_partial_stops_polling_when_done`.
  - `test_resume_requeues_paused`.
  - `test_runs_csv_header`.
- [ ] **Step 2:** Las pruebas deben dar FAIL; implementa; deben dar PASS.
- [ ] **Step 3:** Verifica a mano en Compose: entra al admin, carga la demo y lanza en `replay`. El progreso debe avanzar hasta `done`.
- [ ] **Step 4:** Commit con el mensaje `Admin: acceso, formulario con estimación, progreso, reanudar, publicar y CSV`.

---

### Task 14: Página del reporte

**Files:**
- Create: `app/web/templates/report.html`, `app/web/templates/_disclaimers.html`, `app/web/static/vendor/chart.umd.min.js` (la versión 4, con su licencia)
- Modify: `app/web/main.py`
- Test: `tests/test_web_report.py`

**Interfaces:**
- Consumes: el `report` guardado (Task 9), `pct` y `LABEL_*`.
- **Produces:** las rutas `GET /r/{token}` y `GET /r/{token}/runs.csv`, que es el mismo CSV del admin.
- **Contenido de la página, en este orden:**
  1. **Encabezado:** la pregunta, "Claude Haiku 5.5 via API", el número de corridas y la fecha.
  2. **Titular:**
     - Si alguna fuente tiene `LABEL_MOVES`, se dice con la de mayor efecto: "Your recommendation rate fell from {pct(b0)} to {pct(rate)} when {source} was blocked." Si el efecto es positivo, se usa "rose".
     - Si ninguna la tiene: "None of your sources moved your recommendation rate detectably at this sample size."
  3. **Aviso:** si `brand_absent`, "Claude did not recommend {brand} in the baseline runs."
  4. **Tabla de marcas:** con búsqueda, sin búsqueda e intervalos.
  5. **Tabla de fuentes:**
     - la fuente;
     - "Retrieved in baseline: #k" o "not retrieved in baseline";
     - la tasa sin la fuente;
     - el efecto con su intervalo;
     - la etiqueta.
  6. **Línea de placebos:** "Placebo arms (domains Claude did not retrieve for this question) changed your rate by {lista}."
  7. **Gráfica de dosis** con Chart.js: los puntos y una banda `lo–hi`, la p de tendencia y el texto "What holds up the leader".
  8. **Frase de frecuencia contra causa.**
  9. **Calidad y alertas.**
  10. **Notas.**
  11. **Avisos:** el contenido de `_disclaimers.html`, con los 3 textos exactos de la sección 19.4.
- **Reglas:**
  - El reporte no muestra texto de las respuestas de Claude, así que no hace falta citar.
  - Si el experimento no está `done`, la página dice "This experiment is still running ({ok} of {planned} runs)."
  - El título de la página es `{product_name} · {query}`.

- [ ] **Step 1: Escribe las pruebas** (con `db`). Guarda `build_report(EXP, scenario(), aliases=AL)` de la Task 9 en un experimento `done`. Al hacer GET:
  - responde 200 y contiene `"fell from 83% to 13% when g2.com was blocked"`, `"Moves your rate"`, `"not retrieved in baseline"` y los 3 avisos;
  - el `product_name` de `Settings(product_name="Acme")` aparece en `<title>`;
  - `"Quitafuentes"` y `"Jenga"` no aparecen;
  - un token desconocido responde 404;
  - un experimento `running` muestra "still running".
- [ ] **Step 2:** Las pruebas deben dar FAIL; implementa; deben dar PASS. Revisa a mano que la página se lea bien en un ancho de 390 px.
- [ ] **Step 3:** Commit con el mensaje `Reporte de una página: titular, fuentes, placebos, curva del líder y avisos`.

---

### Task 15: Páginas públicas y lista de espera

**Files:**
- Create: `app/web/templates/{landing,methodology,privacy,terms,waitlist_done}.html`
- Modify: `app/web/main.py`
- Test: `tests/test_web_public.py`

**Interfaces:**
- **Rutas:** `GET /`, `GET /methodology`, `GET /privacy`, `GET /terms` y `POST /waitlist`.
- **Textos fijos de la landing** (las pruebas los buscan):
  - "Which sources actually move Claude's recommendation?"
  - "Dashboards show which pages appear in AI answers. We block them one at a time and measure which ones change whether Claude recommends you."
  - "For B2B SaaS challengers deciding where to invest PR and review-site budgets."
  - "Founder price: $499 per experiment (list $990)"
  - "Program: $1,490"
  - "We don't sell placements or content. We measure."
  - La casilla de consentimiento: "I agree to be contacted about this product and accept the privacy notice."
- **`POST /waitlist`:**
  - el correo se valida con una regex simple;
  - sin consentimiento responde 400 con "Please accept the privacy notice";
  - si el campo trampa `website` viene lleno, responde 200 como si se hubiera guardado, pero no guarda;
  - hay un límite de 5 por hora por IP (con la IP pasada por `sha256(secret_key + ip)`); al pasarse responde 429;
  - un correo repetido responde 200, para no revelar quién ya está inscrito.
- **Privacidad y términos:**
  - Son breves y en inglés.
  - El responsable es "André Butrón, Mexico". Se nombran la LFPDPPP y los derechos ARCO.
  - Datos que se guardan: el correo, la empresa, la fecha del consentimiento y la IP cifrada con hash. Propósito: contactar sobre el producto. Se conservan 12 meses.
  - El contacto es `contact_email`.
  - Al final llevan la nota HTML `<!-- revisar con abogado -->`.
- **Metodología:**
  - los brazos, los placebos, la estadística y las etiquetas;
  - los límites: solo Claude por API, que solo se detectan efectos de unos 30 puntos con 30 corridas, y cómo funciona el bloqueo por ruta;
  - los avisos.

- [ ] **Step 1: Escribe las pruebas.**
  - Todas las rutas GET responden 200 y contienen los textos de arriba.
  - Ninguna página contiene `"Quitafuentes"` ni `"Jenga"`.
  - `POST /waitlist` con `db` cubre: sin consentimiento (400), con consentimiento (200, y queda guardado), campo trampa (200, y no se guarda), el sexto envío de la misma IP (429) y un correo repetido (200).
- [ ] **Step 2:** Las pruebas deben dar FAIL; implementa; deben dar PASS.
- [ ] **Step 3:** Commit con el mensaje `Sitio público: landing, metodología, privacidad, términos y lista de espera`.

---

### Task 16: Estudio público de CRMs 💲

**Files:**
- Create: `data/study/crm_queries.txt`, `scripts/create_study.py`, `app/study.py`, `app/web/templates/study.html`
- Modify: `app/web/main.py`
- Test: `tests/test_study.py`

**Interfaces:**
- **`aggregate_study(reports: list[dict]) -> dict`** devuelve:
  - `n_queries`;
  - `rows`, con una fila por pregunta: `{query, brand, top_by_frequency, top_by_effect, top_by_effect_freq_rank, spearman, max_effect}`;
  - `real_effects`, con los `diff` de todas las fuentes;
  - `placebo_effects`, con los `diff` de todos los placebos;
  - `share_top_differs`, la proporción de preguntas en las que la fuente con más efecto no es la #1 por frecuencia.
- **`create_study.py`:** crea un experimento por cada línea de `crm_queries.txt`, con `brand=None` y `sources=[]`, y los encola. En `live` exige `--yes-spend`. Con `--publish IDs`, marca esos experimentos como públicos.
- **`GET /study`:**
  - si no hay experimentos públicos, dice "No study published yet";
  - si los hay, muestra la tabla de filas, un histograma de efectos reales contra placebos (Chart.js), la frase principal con `share_top_differs`, un enlace a la metodología y los avisos.
- **`crm_queries.txt`:** 10 preguntas en inglés:
  1. best CRM for a small marketing agency
  2. best CRM for startups
  3. best free CRM for small business
  4. best CRM for real estate agents
  5. alternatives to Salesforce for a small team
  6. best HubSpot alternatives
  7. best CRM for a B2B SaaS sales team
  8. easiest CRM for a non-technical team
  9. best CRM for consultants and freelancers
  10. best open-source CRM

  Cada una va escrita como pregunta completa, igual que en el día 1.

- [ ] **Step 1: Escribe las pruebas.**
  - Con el reporte de la Task 9 dos veces (uno de ellos con la fuente principal cambiada), `aggregate_study` da `n_queries == 2`, 4 + 4 elementos en `real_effects` y `share_top_differs` en 0.0 o 0.5, según el escenario.
  - `GET /study` sin datos dice "No study published yet"; con un experimento público muestra su pregunta.
- [ ] **Step 2:** Las pruebas deben dar FAIL; implementa; deben dar PASS. Commit con el mensaje `Estudio: agregación, página pública y script de lanzamiento`.
- [ ] **Step 3 💲 (≈ 69 USD):** solo cuando André diga **"correlo"** y F1 ≥ 0.9 (Task 6). Corre `python -m scripts.create_study --yes-spend`, revisa cada reporte y publica los que pasen las alertas de calidad. Exporta los 10 reportes a `data/study/reports.json` y súbelos con el mensaje `Estudio de CRMs: 10 preguntas`.

---

### Task 17: Publicación en el VPS y README

**Files:**
- Create: `Caddyfile`, `scripts/backup.sh`, `README.md`
- Modify: `compose.yaml`, para agregar el servicio `caddy` con `profiles: ["prod"]`

**Interfaces:**
- **Servicio `caddy`:** `caddy:2-alpine`, puertos 80 y 443, volúmenes `caddy_data` y `caddy_config`. El `Caddyfile` es `{$DOMAIN} { reverse_proxy web:8000 }`.
- **`backup.sh`:** `docker compose exec -T db pg_dump -U app app | gzip > /var/backups/app-$(date +%F).sql.gz`, y borra los respaldos de más de 7 días. Corre con cron a las 03:00.
- **`README.md`:** en inglés, con un resumen en español al final para el curso. Incluye:
  - qué es y para quién;
  - arranque rápido: `cp .env.example .env` y `docker compose up --build`, con la app en `localhost:8000`;
  - el modo de repetición sin internet;
  - un diagrama de la arquitectura;
  - datos y licencias: el código es MIT; nuestras mediciones, CC BY 4.0; los títulos, URLs y fragmentos de terceros quedan excluidos;
  - qué temas del curso usa;
  - el equipo y su evidencia (André construye; Emiliano etiqueta, revisa los alias y abre issues);
  - los límites.

- [ ] **Step 1:** `docker compose --profile prod config -q` no debe dar error.
- [ ] **Step 2: André** crea el VPS (Hetzner CX22, Ubuntu 24.04, con su llave SSH) y compra el dominio con el nombre público. Luego apunta un registro `A` a la IP del VPS.
- [ ] **Step 3:** En el VPS:
  1. Instala Docker con `curl -fsSL https://get.docker.com | sh`.
  2. Clona el repo.
  3. Crea el `.env` de producción con:
     - `ENVIRONMENT=prod`, `PRODUCT_NAME` y `DOMAIN`;
     - `SECRET_KEY`, generada con `openssl rand -hex 32`;
     - `ADMIN_PASSWORD`;
     - `ANTHROPIC_API_KEY`, que debe ser una llave nueva y exclusiva de producción;
     - `ENGINE_MODE=live`.
  4. Levanta todo con `docker compose --profile prod up -d --build`.
  5. Corre `seed_domain_pool` e `import_reports data/study/reports.json`.
- [ ] **Step 4:** `curl -sI https://$DOMAIN/healthz` debe responder `200`. Revisa además en el navegador la landing, `/study` y un reporte.
- [ ] **Step 5:** Commit con el mensaje `Publicación: Caddy, respaldos y README`.

---

### Task 18: Ensayo de la demo (lunes 14)

- [ ] **Step 1 (sin internet):**
  1. Con el wifi apagado, corre `ENGINE_MODE=replay docker compose up`.
  2. Entra al admin, carga la demo y lánzala.
  3. Sigue el progreso hasta que termine, abre el reporte y luego `/study`. Para eso, los reportes del estudio se importan antes con `import_reports`.
  4. Mide el tiempo: debe ser de 10 minutos o menos.
- [ ] **Step 2 (en línea):** repite el mismo guion sobre la URL pública.
- [ ] **Step 3:** Anota cada falla como issue. Las que bloquean la demo se arreglan el lunes; las demás se arreglan el martes 15 o se documentan.
