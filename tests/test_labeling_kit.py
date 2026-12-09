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
