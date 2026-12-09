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


def test_empty_b0_in_study_mode_has_no_source_or_dose_arms():
    arms, notes = intervention_arms(sources=[], b0_domains=[], pool=POOL, seed="q", n_arm=30)
    assert not [a for a in arms if a.kind in ("source", "dose")]
    assert [n for n in notes if n.startswith("D")] == [
        f"D{k} skipped: only 0 domains retrieved in baseline" for k in (2, 4, 8, 16)
    ]


def test_subdomain_source_excludes_its_host_and_registrable_domain():
    pool = ["blog.hubspot.com", "hubspot.com", "x.com", "y.com", "z.com"]
    arms, _ = intervention_arms(sources=[Source("blog.hubspot.com")], b0_domains=[], pool=pool, seed="q", n_arm=30)
    chosen = {a.target for a in arms if a.kind == "placebo"}
    in_p = {entry.removeprefix("www.") for a in arms if a.kind == "placebo_dose" for entry in a.blocked}
    assert chosen | in_p == {"x.com", "y.com", "z.com"}


def test_single_candidate_gives_one_placebo_and_skips_p16():
    arms, notes = intervention_arms(sources=[], b0_domains=_b0(), pool=["only.com"], seed="q", n_arm=30)
    pl = [a for a in arms if a.kind == "placebo"]
    assert [a.code for a in pl] == ["PL:only.com"]
    assert not [a for a in arms if a.kind == "placebo_dose"]
    assert "only 1 placebo domains available for PL arms" in notes
    assert "P16 skipped: no placebo domains left" in notes


def test_different_seed_gives_different_placebos():
    def chosen(seed):
        arms, _ = intervention_arms(sources=[], b0_domains=_b0(), pool=POOL, seed=seed, n_arm=30)
        return [a.target for a in arms if a.kind == "placebo"]

    assert chosen("q") != chosen("otra pregunta")


def test_field_values_per_arm_kind():
    b0, sb = baseline_arms(60, 20)
    assert (b0.target, b0.dose, b0.blocked) == (None, 0, ())
    assert (sb.target, sb.dose, sb.blocked) == (None, None, ())

    arms, _ = intervention_arms(sources=[Source("g2.com", "categories/crm")], b0_domains=_b0(),
                                pool=POOL, seed="q", n_arm=30)
    by_kind = {}
    for a in arms:
        by_kind.setdefault(a.kind, a)
    src, dose, pl, pd = (by_kind[k] for k in ("source", "dose", "placebo", "placebo_dose"))
    assert (src.target, src.dose) == ("g2.com/categories/crm", None)
    assert (dose.code, dose.target, dose.dose) == ("D2", None, 2)
    assert (pl.target, pl.dose, pl.code) == (pl.target, None, f"PL:{pl.target}")
    assert pl.blocked == (pl.target, f"www.{pl.target}")
    assert (pd.target, pd.dose, pd.code) == (None, 16, "P16")
    assert all(a.search is True and a.n == 30 for a in arms)
