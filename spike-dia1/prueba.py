#!/usr/bin/env python3
"""Prueba del día 1 de Quitafuentes. Script PROVISIONAL: no es parte del producto.

Contesta, con dinero real pero poco, las preguntas que deciden si vale la pena
construir el producto (ver diseno/2026-12-02-quitafuentes-saas-diseno.md, sección 10).

Uso, desde proyecto-fdd/spike-dia1 y en este orden:
  uv run python prueba.py cuenta    # ~0.10 USD: versión de la herramienta, límites, costo por corrida
  uv run python prueba.py filtro    # ~3 USD: ¿el bloqueo funciona? (fugas y tasa de búsqueda)
  uv run python prueba.py efecto    # ~15 USD: ¿quitar las 10 fuentes principales mueve las marcas?
  uv run python prueba.py loo       # ~9 USD: ¿el orden causal de fuentes difiere del de frecuencia?
  uv run python prueba.py analiza   # 0 USD: escribe datos/resumen.md

La llave se lee de ../.env (ANTHROPIC_API_KEY). Tope de gasto: SPIKE_BUDGET_USD (35 por omisión).
Si se interrumpe, se puede volver a correr: las corridas ya hechas no se repiten.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import anthropic
import tldextract

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "datos"
DATA.mkdir(exist_ok=True)
RUNS = DATA / "corridas.jsonl"
STATE = DATA / "estado.json"


def load_env() -> None:
    env = ROOT.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()

MODEL = os.environ.get("ENGINE_MODEL", "claude-haiku-5-5")
EXTRACT_MODEL = os.environ.get("EXTRACT_MODEL", "claude-haiku-5-5")
# Precios verificados el 2026-12-03 en platform.claude.com/docs/en/about-claude/pricing.
# Haiku 5.5 cobra 5 veces más cuando el prompt de una petición pasa de 100,000 tokens,
# y los resultados de búsqueda cuentan como tokens de entrada.
PRICE_IN = 0.10 / 1e6
PRICE_OUT = 0.50 / 1e6
PRICE_IN_LONG = 0.50 / 1e6
PRICE_OUT_LONG = 2.50 / 1e6
LONG_PROMPT = 100_000
PRICE_SEARCH = 10 / 1000
BUDGET = float(os.environ.get("SPIKE_BUDGET_USD", "35"))
CONCURRENCY = int(os.environ.get("SPIKE_CONCURRENCY", "6"))
TOOL_VERSIONS = ["web_search_20260318", "web_search_20260209", "web_search_20250305"]

QUERIES = {
    "q1": "What's the best CRM for a small marketing agency?",
    "q2": "What's the best project management software for a startup team of 10 people?",
    "q3": "What is the best password manager for a family?",
    "q4": "What's the best email marketing platform for a small Shopify store?",
    "q5": "What accounting software should a freelancer use?",
    "q6": "What's the best note-taking app for college students?",
}
FILTER_QUERIES = ["q1", "q3"]

_tld = tldextract.TLDExtract(suffix_list_urls=())  # usa la lista incluida; no baja nada


def domain(url: str) -> str:
    r = _tld(url)
    d = getattr(r, "top_domain_under_public_suffix", None) or r.registered_domain
    return (d or r.domain or url).lower()


def blocklist(domains: list[str]) -> list[str]:
    out: list[str] = []
    for d in domains:
        out += [d, f"www.{d}"]
    return out


# ---------------------------------------------------------------- estado y archivos

def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(s: dict) -> None:
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False))


def load_runs(test: str | None = None, ok_only: bool = True) -> list[dict]:
    if not RUNS.exists():
        return []
    out = []
    for line in RUNS.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if test and r["test"] != test:
            continue
        if ok_only and r.get("error"):
            continue
        out.append(r)
    return out


def spent_so_far() -> float:
    return sum(r.get("cost", 0.0) + r.get("extract_cost", 0.0) for r in load_runs(ok_only=False))


# ---------------------------------------------------------------- llamadas a la API

def make_client() -> anthropic.AsyncAnthropic:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Falta ANTHROPIC_API_KEY en proyecto-fdd/.env")
    return anthropic.AsyncAnthropic(max_retries=6)


def search_tool(version: str, blocked: list[str] | None = None, max_uses: int = 5) -> dict:
    t: dict = {"type": version, "name": "web_search", "max_uses": max_uses}
    if version != "web_search_20250305":
        t["allowed_callers"] = ["direct"]  # resultados crudos, sin filtrado por código
    if blocked:
        t["blocked_domains"] = blocked
    return t


def usage_cost(usage) -> tuple[dict, float]:
    inp = (usage.input_tokens or 0) + (getattr(usage, "cache_creation_input_tokens", 0) or 0) + (
        getattr(usage, "cache_read_input_tokens", 0) or 0
    )
    out = usage.output_tokens or 0
    stu = getattr(usage, "server_tool_use", None)
    searches = (stu.web_search_requests or 0) if stu else 0
    # Conservador: si la petición suma más de 100k tokens de entrada, se cobra toda a la tarifa alta.
    long = inp > LONG_PROMPT
    p_in, p_out = (PRICE_IN_LONG, PRICE_OUT_LONG) if long else (PRICE_IN, PRICE_OUT)
    cost = inp * p_in + out * p_out + searches * PRICE_SEARCH
    return {"input_tokens": inp, "output_tokens": out, "searches": searches, "long": int(long)}, cost


async def ask(client, query: str, tools: list[dict]) -> dict:
    """Una corrida. Sigue los turnos en pausa (pause_turn) y suma uso y costo."""
    messages: list = [{"role": "user", "content": query}]
    blocks: list = []
    totals = {"input_tokens": 0, "output_tokens": 0, "searches": 0, "long": 0}
    cost = 0.0
    stop = None
    for _ in range(4):
        kwargs = {"model": MODEL, "max_tokens": 1024, "messages": messages}
        if tools:
            kwargs["tools"] = tools
        msg = await client.messages.create(**kwargs)
        blocks += list(msg.content)
        u, c = usage_cost(msg.usage)
        for k in totals:
            totals[k] += u[k]
        cost += c
        stop = msg.stop_reason
        if stop != "pause_turn":
            break
        messages = [messages[0], {"role": "assistant", "content": msg.content}]
    text, results, cited, search_errors = [], [], [], []
    search_idx = -1
    for b in blocks:
        if b.type == "text":
            text.append(b.text)
            for c in getattr(b, "citations", None) or []:
                u = getattr(c, "url", None)
                if u:
                    cited.append(domain(u))
        elif b.type == "server_tool_use":
            search_idx += 1
        elif b.type == "web_search_tool_result":
            content = b.content
            if isinstance(content, list):
                for pos, r in enumerate(content):
                    results.append(
                        {"search": search_idx, "pos": pos, "url": r.url, "domain": domain(r.url),
                         "title": r.title, "page_age": r.page_age}
                    )
            else:
                search_errors.append(getattr(content, "error_code", str(content)))
    return {"text": "\n".join(text), "results": results, "cited": cited, "search_errors": search_errors,
            "usage": totals, "cost": cost, "stop_reason": stop}


BRAND_TOOL = {
    "name": "record_brands",
    "description": "Record the brands or products that the answer recommends, in order.",
    "input_schema": {
        "type": "object",
        "properties": {
            "recommended": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"brand": {"type": "string"}, "rank": {"type": "integer"}},
                    "required": ["brand", "rank"],
                },
            }
        },
        "required": ["recommended"],
    },
}


async def extract_brands(client, query: str, text: str) -> tuple[list[str], float]:
    if not text.strip():
        return [], 0.0
    prompt = (
        f"Question asked to an AI assistant: {query}\n\n<answer>\n{text}\n</answer>\n\n"
        "List the brands or products that the answer actually recommends as options for the question, "
        "in the order they appear. Use the product's common name (for example 'HubSpot', not "
        "'HubSpot CRM free plan'). Leave out brands mentioned only as things to avoid and websites "
        "mentioned only as sources. If the answer recommends nothing, return an empty list."
    )
    msg = await client.messages.create(
        model=EXTRACT_MODEL, max_tokens=500, tools=[BRAND_TOOL],
        tool_choice={"type": "tool", "name": "record_brands"},
        messages=[{"role": "user", "content": prompt}],
    )
    _, cost = usage_cost(msg.usage)
    brands: list[str] = []
    for b in msg.content:
        if b.type == "tool_use":
            items = sorted(b.input.get("recommended", []), key=lambda x: x.get("rank", 99))
            brands = [norm_brand(i["brand"]) for i in items if i.get("brand")]
    seen, out = set(), []
    for x in brands:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out, cost


GENERIC = ["password manager", "project management", "email marketing", "accounting", "software",
           "platform", "crm", "app", "inc", "com", "io", "hq", "notes"]


def norm_brand(name: str) -> str:
    """Normalización burda, suficiente para la prueba. El producto usará tabla de alias."""
    s = re.sub(r"\(.*?\)", " ", name.lower())
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    changed = True
    while changed and " " in s:
        changed = False
        for g in GENERIC:
            if s.endswith(" " + g):
                s = s[: -len(g) - 1].strip()
                changed = True
    return s


# ---------------------------------------------------------------- lotes

def job(test: str, qid: str, arm: str, idx: int, blocked: list[str] | None, search: bool) -> dict:
    return {"key": f"{test}|{qid}|{arm}|{idx}", "test": test, "qid": qid, "arm": arm, "idx": idx,
            "blocked": blocked, "search": search}


async def run_batch(jobs: list[dict], tool_version: str) -> None:
    done = {r["key"] for r in load_runs()}
    todo = [j for j in jobs if j["key"] not in done]
    random.shuffle(todo)  # mezcla los brazos en el tiempo
    if not todo:
        print("  (nada pendiente en este lote)")
        return
    client = make_client()
    sem = asyncio.Semaphore(CONCURRENCY)
    lock = asyncio.Lock()
    spent = [spent_so_far()]
    count = [0]
    t0 = time.time()
    print(f"  {len(todo)} corridas por hacer · gastado hasta ahora {spent[0]:.2f} USD · tope {BUDGET:.0f} USD")

    async def worker(j: dict) -> None:
        async with sem:
            if spent[0] >= BUDGET:
                return
            q = QUERIES[j["qid"]]
            tools = [search_tool(tool_version, j["blocked"])] if j["search"] else []
            rec = {**j, "ts": time.time(), "model": MODEL, "tool_version": tool_version if j["search"] else None}
            try:
                res = await ask(client, q, tools)
                rec.update(res)
                brands, ecost = await extract_brands(client, q, res["text"])
                rec["brands"], rec["extract_cost"] = brands, ecost
            except Exception as e:  # se registra y se reintenta en la siguiente ejecución
                rec.update({"error": f"{type(e).__name__}: {str(e)[:300]}", "cost": 0.0})
            async with lock:
                with RUNS.open("a") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                spent[0] += rec.get("cost", 0.0) + rec.get("extract_cost", 0.0)
                count[0] += 1
                if count[0] % 10 == 0 or count[0] == len(todo):
                    rate = count[0] / max(time.time() - t0, 1) * 60
                    print(f"  {count[0]}/{len(todo)} · {spent[0]:.2f} USD · {rate:.0f} corridas/min")

    await asyncio.gather(*(worker(j) for j in todo))
    if spent[0] >= BUDGET:
        print(f"  ALTO: se alcanzó el tope de {BUDGET:.0f} USD. Sube SPIKE_BUDGET_USD si quieres seguir.")
    errors = [r for r in load_runs(ok_only=False) if r.get("error") and r["key"] in {j["key"] for j in todo}]
    if errors:
        print(f"  {len(errors)} corridas con error (se reintentan al volver a correr). Ejemplo: {errors[-1]['error']}")


def tool_version_or_exit() -> str:
    v = load_state().get("tool_version")
    if not v:
        sys.exit("Primero corre: uv run python prueba.py cuenta")
    return v


def domain_freq(runs: list[dict], qid: str, arm: str) -> Counter:
    c: Counter = Counter()
    for r in runs:
        if r["qid"] == qid and r["arm"] == arm:
            c.update({d for d in (x["domain"] for x in r["results"])})  # una vez por corrida
    return c


# ---------------------------------------------------------------- pruebas

async def cmd_cuenta() -> None:
    client = make_client()
    q = QUERIES["q1"]
    report, chosen = [], None
    for v in TOOL_VERSIONS:
        try:
            raw = await client.messages.with_raw_response.create(
                model=MODEL, max_tokens=1024, messages=[{"role": "user", "content": q}],
                tools=[search_tool(v, max_uses=2)],
            )
            msg = await raw.parse()
            u, cost = usage_cost(msg.usage)
            n_results = sum(len(b.content) for b in msg.content
                            if b.type == "web_search_tool_result" and isinstance(b.content, list))
            headers = {k: val for k, val in raw.headers.items() if k.lower().startswith("anthropic-ratelimit")}
            report.append({"version": v, "ok": True, **u, "results": n_results, "cost": round(cost, 4),
                           "stop_reason": msg.stop_reason, "headers": headers})
            if chosen is None and n_results > 0:
                chosen = v
        except anthropic.APIStatusError as e:
            report.append({"version": v, "ok": False, "error": f"{e.status_code}: {str(e)[:300]}"})
    try:
        msg = await client.messages.create(model=MODEL, max_tokens=1024, messages=[{"role": "user", "content": q}])
        u, cost = usage_cost(msg.usage)
        report.append({"version": "sin búsqueda", "ok": True, **u, "cost": round(cost, 4)})
    except anthropic.APIStatusError as e:
        report.append({"version": "sin búsqueda", "ok": False, "error": str(e)[:300]})

    total = sum(r.get("cost", 0) for r in report)
    with RUNS.open("a") as f:  # se registra el gasto de esta prueba
        f.write(json.dumps({"key": f"cuenta|{time.time()}", "test": "cuenta", "qid": "q1", "arm": "-",
                            "idx": 0, "results": [], "cost": total, "detail": report}, ensure_ascii=False) + "\n")
    s = load_state()
    s["tool_version"] = chosen
    s["cuenta"] = report
    save_state(s)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nVersión elegida: {chosen} · costo de esta prueba: {total:.3f} USD")
    if not chosen:
        print("Ninguna versión devolvió resultados de búsqueda. Revisar antes de seguir.")


async def cmd_filtro() -> None:
    v = tool_version_or_exit()
    print("Fase 1: base (15 por consulta)")
    await run_batch([job("filtro", q, "B0", i, None, True) for q in FILTER_QUERIES for i in range(15)], v)
    runs = load_runs("filtro")
    s = load_state()
    sel = s.setdefault("filtro", {})
    for q in FILTER_QUERIES:
        if q in sel:
            continue
        freq = domain_freq(runs, q, "B0")
        other = [x for x in FILTER_QUERIES if x != q][0]
        other_freq = domain_freq(runs, other, "B0")
        if not freq:
            sys.exit(f"No hubo resultados de búsqueda en la base de {q}. Revisar antes de seguir.")
        top = freq.most_common(1)[0][0]
        placebo = next((d for d, _ in other_freq.most_common() if d not in freq), "example-placebo-domain.com")
        sel[q] = {"top": top, "placebo": placebo}
    save_state(s)
    print("Fase 2: bloquear el dominio principal y un placebo (15 c/u)")
    jobs = []
    for q in FILTER_QUERIES:
        jobs += [job("filtro", q, "BLOQ1", i, blocklist([sel[q]["top"]]), True) for i in range(15)]
        jobs += [job("filtro", q, "PLAC1", i, blocklist([sel[q]["placebo"]]), True) for i in range(15)]
    await run_batch(jobs, v)
    print("Listo. Corre 'analiza' para ver fugas y tasa de búsqueda.")


async def cmd_efecto() -> None:
    v = tool_version_or_exit()
    print("Fase 1: base y sin búsqueda (40 c/u, 6 consultas)")
    jobs = []
    for q in QUERIES:
        jobs += [job("efecto", q, "B0", i, None, True) for i in range(40)]
        jobs += [job("efecto", q, "SB", i, None, False) for i in range(40)]
    await run_batch(jobs, v)
    runs = load_runs("efecto")
    s = load_state()
    sel = s.setdefault("efecto", {})
    for q in QUERIES:
        if q not in sel:
            sel[q] = {"top10": [d for d, _ in domain_freq(runs, q, "B0").most_common(10)]}
    save_state(s)
    print("Fase 2: bloquear los 10 dominios más recuperados (40 por consulta)")
    await run_batch([job("efecto", q, "D10", i, blocklist(sel[q]["top10"]), True)
                     for q in QUERIES for i in range(40)], v)
    print("Listo. Corre 'loo' y luego 'analiza'.")


def brand_rates(runs: list[dict], qid: str, arm: str) -> tuple[Counter, int]:
    rs = [r for r in runs if r["qid"] == qid and r["arm"] == arm]
    c: Counter = Counter()
    for r in rs:
        c.update(set(r.get("brands", [])))
    return c, len(rs)


def biggest_mover(runs: list[dict], qid: str) -> tuple[str | None, float]:
    b0, n0 = brand_rates(runs, qid, "B0")
    d10, n1 = brand_rates(runs, qid, "D10")
    if not n0 or not n1:
        return None, 0.0
    best, diff = None, 0.0
    for b in set(b0) | set(d10):
        d = b0[b] / n0 - d10[b] / n1
        if abs(d) > abs(diff):
            best, diff = b, d
    return best, diff


async def cmd_loo() -> None:
    v = tool_version_or_exit()
    runs = load_runs("efecto")
    s = load_state()
    if "efecto" not in s:
        sys.exit("Primero corre 'efecto'.")
    sel = s.setdefault("loo", {})
    if not sel:
        movers = sorted(((q, *biggest_mover(runs, q)) for q in QUERIES), key=lambda x: -abs(x[2]))[:2]
        for q, brand, diff in movers:
            sel[q] = {"brand": brand, "diff_D10": round(diff, 3),
                      "top5": [d for d, _ in domain_freq(runs, q, "B0").most_common(5)]}
        save_state(s)
    print(f"Quitar uno por uno los 5 dominios principales en: {', '.join(sel)} (30 c/u)")
    jobs = []
    for q, info in sel.items():
        for d in info["top5"]:
            jobs += [job("loo", q, f"LOO:{d}", i, blocklist([d]), True) for i in range(30)]
    await run_batch(jobs, v)
    print("Listo. Corre 'analiza'.")


# ---------------------------------------------------------------- estadística

def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Prueba exacta de Fisher para [[a, b], [c, d]]."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def prob(x: int) -> float:
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)

    p_obs = prob(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p_obs * (1 + 1e-9)))


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float:
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else float("nan")


def pct(x: float) -> str:
    return f"{100 * x:.0f} %"


# ---------------------------------------------------------------- análisis

def cmd_analiza() -> None:
    s = load_state()
    all_runs = load_runs(ok_only=False)
    out: list[str] = ["# Prueba del día 1: resumen", ""]
    gasto = sum(r.get("cost", 0) + r.get("extract_cost", 0) for r in all_runs)
    searched = [r for r in all_runs if not r.get("error") and r.get("search") and r["test"] != "cuenta"]
    out.append(f"- Gasto total: **{gasto:.2f} USD** · corridas con búsqueda: {len(searched)} · "
               f"errores: {sum(1 for r in all_runs if r.get('error'))}")
    if searched:
        mc = sum(r["cost"] for r in searched) / len(searched)
        mt = sum(r["usage"]["input_tokens"] for r in searched) / len(searched)
        ms = sum(r["usage"]["searches"] for r in searched) / len(searched)
        out.append(f"- Costo medio por corrida con búsqueda: **{mc:.4f} USD** (supuesto del diseño: 0.022) · "
                   f"tokens de entrada medios: {mt:,.0f} · búsquedas por corrida: {ms:.2f}")
    out.append(f"- Versión de la herramienta: `{s.get('tool_version')}` · modelo: `{MODEL}`")
    out.append("")

    # Prueba 2: filtro
    runs = load_runs("filtro")
    if runs and "filtro" in s:
        out += ["## Prueba 2: ¿el bloqueo funciona?", "",
                "| Consulta | Brazo | Corridas | Buscó | Fugas | Dominio bloqueado |", "|---|---|---|---|---|---|"]
        worst = 0.0
        for q, info in s["filtro"].items():
            for arm, d in (("B0", None), ("BLOQ1", info["top"]), ("PLAC1", info["placebo"])):
                rs = [r for r in runs if r["qid"] == q and r["arm"] == arm]
                if not rs:
                    continue
                did = sum(1 for r in rs if r["usage"]["searches"] > 0) / len(rs)
                leak = (sum(1 for r in rs if d and any(x["domain"] == d for x in r["results"])) / len(rs)) if d else 0
                if arm == "BLOQ1":
                    worst = max(worst, leak)
                out.append(f"| {q} | {arm} | {len(rs)} | {pct(did)} | {pct(leak) if d else '-'} | {d or '-'} |")
        min_search = min((sum(1 for r in runs if r["qid"] == q and r["usage"]["searches"] > 0) /
                          max(1, sum(1 for r in runs if r["qid"] == q))) for q in s["filtro"])
        ok = worst <= 0.02 and min_search >= 0.8
        out += ["", f"**Veredicto:** {'PASA' if ok else 'NO PASA'} (fugas máx. {pct(worst)}, umbral 2 %; "
                    f"búsqueda mín. {pct(min_search)}, umbral 80 %).", ""]

    # Prueba 3: efecto
    runs = load_runs("efecto")
    if runs:
        out += ["## Prueba 3: ¿quitar fuentes mueve las marcas?", "",
                "Tasa de recomendación de las marcas que más se mueven (B0 = con búsqueda; "
                "D10 = sin los 10 dominios principales; SB = sin búsqueda).", "",
                "| Consulta | Marca | B0 | D10 | SB | B0−D10 | p (Fisher) |", "|---|---|---|---|---|---|---|"]
        max_move = 0.0
        for q in QUERIES:
            b0, n0 = brand_rates(runs, q, "B0")
            d10, n1 = brand_rates(runs, q, "D10")
            sb, n2 = brand_rates(runs, q, "SB")
            if not (n0 and n1):
                continue
            brands = sorted(set(b0) | set(d10), key=lambda b: -abs(b0[b] / n0 - d10[b] / n1))[:3]
            for b in brands:
                diff = b0[b] / n0 - d10[b] / n1
                max_move = max(max_move, abs(diff))
                p = fisher_two_sided(b0[b], n0 - b0[b], d10[b], n1 - d10[b])
                sbr = pct(sb[b] / n2) if n2 else "-"
                out.append(f"| {q} | {b} | {pct(b0[b] / n0)} ({n0}) | {pct(d10[b] / n1)} ({n1}) | {sbr} | "
                           f"{100 * diff:+.0f} pts | {p:.3f} |")
        ok = max_move >= 0.25
        out += ["", f"**Veredicto:** {'PASA' if ok else 'NO PASA'} (movimiento máximo {100 * max_move:.0f} puntos; "
                    "umbral 25).", ""]
        out += ["Tasa de búsqueda y fugas en D10:", ""]
        for q in QUERIES:
            rs = [r for r in runs if r["qid"] == q and r["arm"] == "D10"]
            top10 = set(s.get("efecto", {}).get(q, {}).get("top10", []))
            if rs:
                leak = sum(1 for r in rs if any(x["domain"] in top10 for x in r["results"])) / len(rs)
                did = sum(1 for r in rs if r["usage"]["searches"] > 0) / len(rs)
                out.append(f"- {q}: buscó {pct(did)}, fugas {pct(leak)}")
        out.append("")

    # Prueba 4: causal contra frecuencia
    runs_loo = load_runs("loo")
    if runs_loo and "loo" in s:
        base = load_runs("efecto")
        out += ["## Prueba 4: ¿el orden causal difiere del orden por frecuencia?", ""]
        for q, info in s["loo"].items():
            b = info["brand"]
            b0, n0 = brand_rates(base, q, "B0")
            r0 = b0[b] / n0 if n0 else 0
            out += [f"### {q} · marca: {b} (B0 {pct(r0)}, cambio con D10 {100 * info['diff_D10']:+.0f} pts)", "",
                    "| Dominio | Lugar por frecuencia | Corridas | Tasa sin él | Efecto | p |", "|---|---|---|---|---|---|"]
            effects = []
            for i, d in enumerate(info["top5"], 1):
                c, n = brand_rates(runs_loo, q, f"LOO:{d}")
                if not n:
                    continue
                rate = c[b] / n
                eff = r0 - rate
                p = fisher_two_sided(b0[b], n0 - b0[b], c[b], n - c[b])
                effects.append((i, abs(eff)))
                out.append(f"| {d} | {i} | {n} | {pct(rate)} | {100 * -eff:+.0f} pts | {p:.3f} |")
            if len(effects) >= 3:
                rho = spearman([-i for i, _ in effects], [e for _, e in effects])
                top_causal = max(effects, key=lambda x: x[1])[0]
                out += ["", f"Spearman entre frecuencia y efecto: **{rho:.2f}** · el dominio con más efecto "
                            f"es el #{top_causal} por frecuencia.", ""]
        out += ["**Cómo leerlo:** si en ambas consultas el dominio con más efecto es el #1 por frecuencia y la "
                "correlación es alta, el orden causal no agrega información sobre el de frecuencia y hay que "
                "replantear el valor del producto. Si difieren, ese es el argumento de venta.", ""]

    out += ["---", "Normalización de marcas burda (minúsculas y sufijos genéricos). Con 30–40 corridas por brazo "
            "solo se detectan efectos grandes. Es una prueba de viabilidad, no el estudio."]
    (DATA / "resumen.md").write_text("\n".join(out))
    print("\n".join(out))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prueba", choices=["cuenta", "filtro", "efecto", "loo", "analiza"])
    a = ap.parse_args()
    if a.prueba == "analiza":
        cmd_analiza()
    else:
        asyncio.run({"cuenta": cmd_cuenta, "filtro": cmd_filtro, "efecto": cmd_efecto, "loo": cmd_loo}[a.prueba]())


if __name__ == "__main__":
    main()
