import csv
import io
import json
from datetime import datetime, timezone

import pytest

from app.extract import AliasMap
from app.report import (LABEL_MOVES, LABEL_NONE, LABEL_POSSIBLE, RUNS_CSV_COLUMNS, _label, build_report, leader_brand,
                        pct, runs_csv)


def run(code, kind, i, brands, domains=(), target=None, dose=None, search=True, stop="end_turn", blocked=()):
    return {"key": f"1|{code}|{i}", "idx": i, "status": "ok", "code": code, "kind": kind, "target": target,
            "dose": dose, "search": search, "blocked": list(blocked), "text": "t", "cited": [],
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


def with_raws(runs, brand, raws):
    """Escribe en las menciones de `brand` de las corridas de B0 su `raw` (cómo lo escribió Claude), una forma por
    corrida y en orden; las menciones que sobran se quedan sin `raw`."""
    forms = iter(raws)
    for x in runs:
        if x["code"] != "B0":
            continue
        for item in x["brands"] or []:
            if item["brand"] == brand and (raw := next(forms, None)) is not None:
                item["raw"] = raw
    return runs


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


# --- pruebas adicionales ---

def test_arm_with_only_errors_has_no_data_and_does_not_shift_q():
    base = {x["source"]: x for x in build_report(EXP, scenario(), aliases=AL)["sources"]}
    rs = scenario()
    for i in range(5):
        x = run("SRC:ghost.example", "source", i, [], target="ghost.example", blocked=["ghost.example"])
        x["status"] = "error"
        x["results"] = None
        x["brands"] = None
        rs.append(x)
    exp = {**EXP, "sources": [*EXP["sources"], "ghost.example"]}
    r = build_report(exp, rs, aliases=AL)
    s = {x["source"]: x for x in r["sources"]}
    ghost = s["ghost.example"]
    assert ghost["n"] == 0 and ghost["label"] == LABEL_NONE
    assert ghost["diff"] is None and ghost["diff_lo"] is None and ghost["diff_hi"] is None
    assert ghost["p"] is None and ghost["q"] is None and ghost["rate"] == 0.0
    assert r["sources"][-1]["source"] == "ghost.example"
    for k in base:
        assert s[k]["q"] == pytest.approx(base[k]["q"])
    assert r["quality"]["error_rate"] == pytest.approx(5 / (len(scenario()) + 5))
    json.dumps(r, allow_nan=False)


def test_study_mode_without_sources():
    r = build_report({**EXP, "sources": []}, scenario(), aliases=AL)
    assert r["mode"] == "study"


def test_single_dose_series_when_target_is_leader():
    rs = scenario()
    # monday pasa a ser el líder en B0: hubspot deja de recomendarse
    for x in rs:
        if x["code"] == "B0":
            x["brands"] = [b for b in x["brands"] if b["brand"] != "hubspot"]
    r = build_report(EXP, rs, aliases=AL)
    assert [s["brand"] for s in r["dose"]["series"]] == ["monday"]
    assert r["dose"]["series"][0]["role"] == "client"
    b = {x["brand"]: x for x in r["brands"]}
    assert b["monday"]["is_client"] and b["monday"]["is_leader"]


def test_label_thresholds():
    assert _label(0.0999, 0.0) == LABEL_MOVES
    assert _label(0.10, 0.10) == LABEL_POSSIBLE
    assert _label(0.10, -0.10) == LABEL_POSSIBLE
    assert _label(0.10, 0.0999) == LABEL_NONE
    assert _label(0.5, 0.0) == LABEL_NONE


def test_pct_rounding():
    assert pct(0.825) == "83%"
    assert pct(0.0) == "0%"
    assert pct(1.0) == "100%"


def test_report_is_strict_json():
    r = build_report(EXP, scenario(), aliases=AL)
    assert json.loads(json.dumps(r, allow_nan=False)) == r
    assert r["date"] == "2026-12-12" and r["n_runs"] == len(scenario())


def test_exact_ten_point_diff_is_possible_effect_despite_float_error():
    # 9/30 - 8/40 es exactamente 0.10 pero en flotantes da 0.09999999999999998
    rs = [run("B0", "baseline", i, ["monday"] if i < 8 else [], dose=0) for i in range(40)]
    rs += [run("SRC:x.com", "source", i, ["monday"] if i < 9 else [], target="x.com", blocked=["x.com"])
           for i in range(30)]
    r = build_report({**EXP, "sources": ["x.com"]}, rs, aliases=AL)
    src = r["sources"][0]
    assert src["diff"] < 0.10 and pct(src["diff"]) == "10%"
    assert src["q"] >= 0.10 and src["label"] == LABEL_POSSIBLE
    assert _label(0.5, 0.09999999999999998) == LABEL_POSSIBLE
    assert _label(0.5, 0.0999) == LABEL_NONE


def test_study_mode_source_target_ip_or_underscore_does_not_crash():
    rs = scenario()
    for tgt in ("192.168.0.1", "foo_bar.example.com"):
        rs += [run(f"SRC:{tgt}", "source", i, [], target=tgt, blocked=[tgt]) for i in range(5)]
    r = build_report({**EXP, "sources": []}, rs, aliases=AL)
    s = {x["source"]: x for x in r["sources"]}
    assert r["mode"] == "study" and s["192.168.0.1"]["n"] == 5 and s["foo_bar.example.com"]["freq_rank"] is None


def test_leader_brand_tie_and_none():
    def b0(*groups):
        return [run("B0", "baseline", i, list(g)) for i, g in enumerate(groups)]
    assert leader_brand(b0(["zeta", "alpha"], ["zeta", "alpha"], ["zeta"]), AL) == "zeta"
    assert leader_brand(b0(["zeta", "alpha"], ["zeta", "alpha"]), AL) == "alpha"
    assert leader_brand(b0([], []), AL) is None
    assert leader_brand([], AL) is None


def test_alert_for_arm_with_fewer_than_half_ok_runs():
    rs = scenario()
    for i in range(4):   # 1 de 4: alerta
        x = run("SRC:ghost.example", "source", i, ["monday"], target="ghost.example", blocked=["ghost.example"])
        if i:
            x.update(status="error", results=None, brands=None)
        rs.append(x)
    for i in range(4):   # 2 de 4: exactamente la mitad, sin alerta
        x = run("SRC:half.example", "source", i, ["monday"], target="half.example", blocked=["half.example"])
        if i >= 2:
            x.update(status="error", results=None, brands=None)
        rs.append(x)
    exp = {**EXP, "sources": [*EXP["sources"], "ghost.example", "half.example"]}
    alerts = build_report(exp, rs, aliases=AL)["quality"]["alerts"]
    assert "Only 1 of 4 runs succeeded in SRC:ghost.example" in alerts
    assert not any("half.example" in a for a in alerts)


# --- nombres a mostrar (R65) ---

def _displays(rs, exp=EXP, aliases=AL):
    return {b["brand"]: b["display"] for b in build_report(exp, rs, aliases=aliases)["brands"]}


def test_display_is_the_raw_form_claude_wrote_most_often_in_the_baseline():
    # "HubSpot" dos veces y "HubSpot CRM" una: la tabla del estudio y la página dicen "HubSpot".
    rs = with_raws(scenario(), "hubspot", ["HubSpot", "HubSpot CRM", " HubSpot "])
    assert _displays(rs) == {"hubspot": "HubSpot", "monday": "monday"}  # monday no trae raw: su nombre normalizado


def test_display_ties_go_to_the_alphabetically_first_form():
    rs = with_raws(scenario(), "hubspot", ["HubSpot CRM", "HubSpot"])  # 1 y 1; la primera en aparecer no gana
    assert _displays(rs)["hubspot"] == "HubSpot"


def test_display_counts_only_the_ok_baseline_runs_with_the_alias_matching_of_the_rates():
    rs = with_raws(scenario(), "hubspot", ["HubSpot"])
    for x in rs:
        if x["code"] == "SB":  # sin búsqueda no cuenta, aunque lo escriba 18 veces
            x["brands"] = [{**b, "raw": "HUBSPOT"} for b in x["brands"]]
    failed = next(x for x in rs if x["code"] == "B0" and x["idx"] == 5)
    failed["status"] = "error"
    failed["brands"] = [{"brand": "hubspot", "raw": "Hub Spot Inc", "label": "recommended", "rank": 1}]
    for x in rs:  # "Hub" es un alias escrito de HubSpot: dos menciones en B0, de cualquier etiqueta
        if x["code"] == "B0" and x["idx"] in (1, 2):
            x["brands"].append({"brand": "hub", "raw": "Hub", "label": "not_recommended", "rank": 9})
    aliases = AliasMap.for_experiment("monday", [], ["HubSpot|Hub"])
    assert _displays(rs, {**EXP, "competitors": ["HubSpot|Hub"]}, aliases)["hubspot"] == "Hub"


def test_display_adds_one_key_and_keeps_the_rows_and_their_order():
    before = build_report(EXP, scenario(), aliases=AL)["brands"]
    after = build_report(EXP, with_raws(scenario(), "hubspot", ["HubSpot"]), aliases=AL)["brands"]
    assert [b["brand"] for b in after] == [b["brand"] for b in before] == ["hubspot", "monday"]
    assert [{k: v for k, v in b.items() if k != "display"} for b in after] == [
        {k: v for k, v in b.items() if k != "display"} for b in before]
    assert set(after[0]) == {"brand", "display", "is_client", "is_leader", "b0", "sb"}
    # Una marca escrita que Claude nunca nombró en B0 conserva su nombre normalizado.
    rs = scenario()
    assert _displays(rs, {**EXP, "competitors": ["Pipedrive"]}, AliasMap.for_experiment("monday", [], ["Pipedrive"]))[
        "pipedrive"] == "pipedrive"


# --- CSV de corridas ---

def _csv_rows(exp, runs):
    return list(csv.reader(io.StringIO(runs_csv(exp, runs))))


def test_runs_csv_flags_recommendation_and_leaks_per_run():
    exp = {**EXP, "brand": "Monday", "brand_aliases": ["Monday CRM"]}
    failed = run("SRC:g2.com", "source", 1, [], target="g2.com", blocked=["g2.com", "www.g2.com"])
    failed.update(status="error", results=None, brands=None, searches=None, stop_reason=None, cost_usd=0.0012)
    pending = run("SRC:g2.com", "source", 2, [], target="g2.com", blocked=["g2.com", "www.g2.com"])
    pending.update(status="pending", results=None, brands=None, searches=None, stop_reason=None, cost_usd=0.0)
    runs = [
        run("B0", "baseline", 0, ["Monday CRM", "hubspot"], ["g2.com", "reddit.com"], dose=0),  # alias de la marca
        run("B0", "baseline", 1, ["hubspot"], dose=0),
        run("SRC:g2.com", "source", 0, [], ["www.g2.com", "capterra.com"], target="g2.com",
            blocked=["g2.com", "www.g2.com"], stop="max_tokens"),  # fuga: www.g2.com estaba bloqueado
        failed,
        pending,
    ]
    rows = _csv_rows(exp, runs)
    assert ",".join(rows[0]) == "key,arm,kind,idx,status,recommended,n_results,leak,searches,stop_reason,cost_usd"
    assert tuple(rows[0]) == RUNS_CSV_COLUMNS
    assert rows[1:] == [
        ["1|B0|0", "B0", "baseline", "0", "ok", "1", "2", "0", "1", "end_turn", "0.016500"],
        ["1|B0|1", "B0", "baseline", "1", "ok", "0", "0", "0", "1", "end_turn", "0.016500"],
        ["1|SRC:g2.com|0", "SRC:g2.com", "source", "0", "ok", "0", "2", "1", "1", "max_tokens", "0.016500"],
        ["1|SRC:g2.com|1", "SRC:g2.com", "source", "1", "error", "", "", "", "", "", "0.001200"],
        ["1|SRC:g2.com|2", "SRC:g2.com", "source", "2", "pending", "", "", "", "", "", "0.000000"],
    ]


def test_runs_csv_compares_the_canonical_brand_and_counts_only_the_label_recommended():
    exp = {**EXP, "brand": "HubSpot", "brand_aliases": [], "competitors": ["Monday|monday.com"]}
    r = run("B0", "baseline", 0, ["HubSpot CRM"], dose=0)
    conditional = run("B0", "baseline", 1, [], dose=0)
    conditional["brands"] = [{"brand": "hubspot", "label": "conditional", "rank": 1}]
    assert [row[5] for row in _csv_rows(exp, [r, conditional])[1:]] == ["1", "0"]


def test_runs_csv_leaves_recommended_empty_while_the_study_has_no_brand():
    exp = {**EXP, "brand": None, "brand_aliases": [], "sources": []}  # modo estudio antes de terminar B0
    rows = _csv_rows(exp, [run("B0", "baseline", 0, ["hubspot"], ["g2.com"], dose=0)])
    assert rows[1][5:8] == ["", "1", "0"]


def test_runs_csv_with_no_runs_is_only_the_header():
    assert runs_csv(EXP, []) == ",".join(RUNS_CSV_COLUMNS) + "\r\n"
