import pytest

from scripts.eval_extraction import estimate_cost, main, prf, read_gold, read_muestra


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def test_prf():
    assert prf({("k1", "hubspot"), ("k1", "zoho")}, {("k1", "hubspot"), ("k1", "pipedrive")}) == (0.5, 0.5, 0.5)


def test_prf_is_total():
    assert prf(set(), set()) == (1.0, 1.0, 1.0)
    assert prf({("k", "a")}, set()) == (0.0, 0.0, 0.0)
    assert prf(set(), {("k", "a")}) == (0.0, 0.0, 0.0)
    assert prf({("k", "a")}, {("k", "a")}) == (1.0, 1.0, 1.0)


def test_read_gold_maps_labels_and_tracks_reviewed_keys(tmp_path):
    p = write(tmp_path / "e.csv",
              "run_key,brand,label,rank\n"
              "k1,HubSpot CRM,recomendada,1\n"
              "k1,Salesforce,condicional,2\n"
              "k1,Zoho,no_recomendada,3\n"
              "k2,,,\n"
              "k3,Monday.com,recomendada,1\n")
    gold, keys = read_gold(p)
    assert gold == {("k1", "hubspot"), ("k3", "monday")}
    assert keys == {"k1", "k2", "k3"}


def test_read_gold_tolerates_bom_and_rejects_unknown_label(tmp_path):
    p = tmp_path / "e.csv"
    p.write_bytes("﻿run_key,brand,label,rank\nk1,HubSpot,recomendada,1\n".encode("utf-8"))
    assert read_gold(p) == ({("k1", "hubspot")}, {"k1"})
    bad = write(tmp_path / "bad.csv", "run_key,brand,label,rank\nk1,HubSpot,quizas,1\n")
    with pytest.raises(ValueError, match="quizas"):
        read_gold(bad)


def test_read_muestra(tmp_path):
    p = write(tmp_path / "m.csv", 'run_key,query,answer,cited_domains\nk1,q1,"a\nb",x.com\n')
    assert read_muestra(p) == {"k1": ("q1", "a\nb")}


def test_estimate_cost():
    assert estimate_cost(200) == pytest.approx(0.04)


def test_main_without_flag_never_spends(tmp_path, capsys):
    labels = write(tmp_path / "e.csv", "run_key,brand,label,rank\nk1,HubSpot,recomendada,1\nk2,,,\n")
    muestra = write(tmp_path / "m.csv", "run_key,query,answer,cited_domains\nk1,q,a,\nk2,q,b,\nk3,q,c,\n")
    out_path = tmp_path / "p.jsonl"
    assert main(["--labels", str(labels), "--muestra", str(muestra), "--out", str(out_path)]) == 0
    out = capsys.readouterr().out
    assert "2 answers" in out and "--yes-spend" in out
    assert not out_path.exists()


def test_main_without_labels_file_explains(tmp_path, capsys):
    muestra = write(tmp_path / "m.csv", "run_key,query,answer,cited_domains\n")
    assert main(["--labels", str(tmp_path / "nope.csv"), "--muestra", str(muestra)]) == 0
    assert "nope.csv" in capsys.readouterr().out
    assert main(["--labels", str(tmp_path / "nope.csv"), "--muestra", str(muestra), "--yes-spend"]) == 1


async def test_extract_all_records_failures_instead_of_raising():
    from app.extract import BrandLabel
    from scripts.eval_extraction import _extract_all

    class Fake:
        async def extract(self, query, text):
            if text == "bad":
                raise RuntimeError("brand extraction ended with stop_reason=refusal")
            return [BrandLabel("hubspot", "HubSpot", "recommended", 1)], 0.0002

    out = await _extract_all(Fake(), [("k1", "q", "ok"), ("k2", "q", "bad")])
    assert out["k1"]["brands"] == [{"brand": "hubspot", "raw": "HubSpot", "label": "recommended", "rank": 1}]
    assert out["k2"]["brands"] is None and "refusal" in out["k2"]["error"]
