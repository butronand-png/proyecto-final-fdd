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


# --- Decisión: sufijos desconocidos se aceptan ---

def test_unknown_suffix_is_accepted():
    assert normalize_source("nobody.example") == Source("nobody.example", "")
    assert normalize_source("https://www.Nobody.example/a/b?x=1") == Source("nobody.example", "a/b")

def test_unknown_suffix_gets_www_block_entry():
    assert block_entries(Source("nobody.example")) == ["nobody.example", "www.nobody.example"]

@pytest.mark.parametrize("raw", ["co.uk", "2001:db8::1", "[::1]", "https://[2001:db8::1]/x", "g2..com", "-g2.com", "g2.com:abc", "127.1", "10.0.0.256", "999.999.999.999"])
def test_normalize_source_rejects_more(raw):
    with pytest.raises(ValueError):
        normalize_source(raw)

@pytest.mark.parametrize("value,expected", [
    ("https://www.nobody.example/x", "nobody.example"),
    ("WWW.Nobody.Example", "nobody.example"),
    ("http://192.168.0.1/x", "192.168.0.1"),
    ("localhost", "localhost"),
    ("https://localhost:8000/x", "localhost"),
    ("https://[2001:db8::1]/x", "2001:db8::1"),
])
def test_registrable_domain_never_raises_on_fallback(value, expected):
    assert registrable_domain(value) == expected

def test_error_messages_name_the_entry():
    with pytest.raises(ValueError, match="not a domain"):
        normalize_source("not a domain")
    with pytest.raises(ValueError, match="bad entry!"):
        parse_sources("g2.com\nbad entry!")

def test_is_blocked_with_unknown_suffix_and_garbage():
    assert is_blocked("https://www.nobody.example/x", ["nobody.example"]) is True
    assert is_blocked("not a url", ["g2.com"]) is False

def test_parse_sources_duplicates_ignore_case_but_path_case_is_kept():
    with pytest.raises(ValueError, match="Duplicate source"):
        parse_sources("g2.com/Cat\ng2.com/cat")
    assert normalize_source("g2.com/Cat").path == "Cat"
