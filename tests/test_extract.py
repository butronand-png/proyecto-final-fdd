import pytest

from app.config import Settings
from app.extract import (
    AliasMap,
    BrandLabel,
    ClaudeExtractor,
    NullExtractor,
    make_extractor,
    normalize_brand,
    recommended_brands,
)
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


def test_alias_map_without_brand_or_groups():
    assert AliasMap().canonical("Pipedrive CRM") == "pipedrive"
    a = AliasMap.for_experiment(None, [], ["Zoho|Zoho One"])
    assert a.canonical("Zoho One") == "zoho"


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


async def test_extract_keeps_raw_and_renumbers_rank():
    use = B(type="tool_use", input={"brands": [
        {"brand": "Zoho CRM (free plan)", "label": "recommended", "rank": 7}]})
    client = fake_client([fake_message([use], "tool_use")])
    labels, _ = await ClaudeExtractor(client, model="claude-haiku-5-5").extract("q", "text")
    assert labels == [BrandLabel(brand="zoho", raw="Zoho CRM (free plan)", label="recommended", rank=1)]
    assert labels[0].to_json() == {"brand": "zoho", "raw": "Zoho CRM (free plan)",
                                   "label": "recommended", "rank": 1}


async def test_extract_request_has_prompt_and_limits():
    use = B(type="tool_use", input={"brands": []})
    client = fake_client([fake_message([use], "tool_use")])
    await ClaudeExtractor(client, model="claude-haiku-5-5").extract("best crm?", "Use HubSpot.")
    call = client.messages.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert call["max_tokens"] == 1000
    assert call["tools"][0]["name"] == "record_brands"
    prompt = call["messages"][0]["content"]
    assert "best crm?" in prompt and "<answer>\nUse HubSpot.\n</answer>" in prompt
    assert "alternatives to" in prompt


async def test_empty_text_costs_nothing():
    assert await ClaudeExtractor(fake_client([]), model="claude-haiku-5-5").extract("q", "   ") == ([], 0.0)


@pytest.mark.parametrize("stop", ["max_tokens", "refusal"])
async def test_extract_raises_on_truncated_or_refused(stop):
    use = B(type="tool_use", input={"brands": [{"brand": "A", "label": "recommended", "rank": 1}]})
    client = fake_client([fake_message([use], stop)])
    with pytest.raises(RuntimeError, match=stop):
        await ClaudeExtractor(client, model="claude-haiku-5-5").extract("q", "text")


async def test_extract_raises_without_tool_use_block():
    client = fake_client([fake_message([B(type="text", text="hi")], "end_turn")])
    with pytest.raises(RuntimeError, match="record_brands"):
        await ClaudeExtractor(client, model="claude-haiku-5-5").extract("q", "text")


@pytest.mark.parametrize("payload", [
    {},
    {"brands": "HubSpot"},
    {"brands": None},
    {"brands": ["HubSpot", 3, None]},
    {"brands": [{"label": "recommended", "rank": 1}, {"brand": "", "rank": 2}, {"brand": "  ", "rank": 3},
                {"brand": 5, "rank": 4}]},
])
async def test_extract_malformed_payload_never_raises(payload):
    client = fake_client([fake_message([B(type="tool_use", input=payload)], "tool_use")])
    labels, cost = await ClaudeExtractor(client, model="claude-haiku-5-5").extract("q", "text")
    assert labels == [] and cost > 0


async def test_extract_bad_rank_goes_last_and_bad_label_is_not_recommended():
    use = B(type="tool_use", input={"brands": [
        {"brand": "NoRank", "label": "recommended"},
        {"brand": "StrRank", "label": "recommended", "rank": "1"},
        {"brand": "FloatRank", "label": "recommended", "rank": 1.5},
        {"brand": "Second", "label": None, "rank": 2},
        {"brand": "First", "rank": 1}]})
    client = fake_client([fake_message([use], "tool_use")])
    labels, _ = await ClaudeExtractor(client, model="claude-haiku-5-5").extract("q", "text")
    assert [(l.brand, l.label) for l in labels] == [
        ("first", "not_recommended"), ("second", "not_recommended"), ("norank", "recommended"),
        ("strrank", "recommended"), ("floatrank", "recommended")]
    assert [l.rank for l in labels] == [1, 2, 3, 4, 5]


def test_recommended_brands_uses_aliases_and_ignores_conditional():
    a = AliasMap.for_experiment("monday", ["monday CRM"], [])
    brands = [{"brand": "monday crm", "label": "recommended", "rank": 1},
              {"brand": "salesforce", "label": "conditional", "rank": 2}]
    assert recommended_brands(brands, a) == {"monday"}


async def test_null_extractor_refuses():
    with pytest.raises(RuntimeError, match="no brands in replay record"):
        await NullExtractor().extract("q", "text")


def test_make_extractor_replay_is_null():
    assert isinstance(make_extractor(Settings(engine_mode="replay", _env_file=None)), NullExtractor)


@pytest.mark.parametrize("key", [None, ""])
def test_make_extractor_live_requires_key(key):
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        make_extractor(Settings(engine_mode="live", anthropic_api_key=key, _env_file=None))


def test_make_extractor_live_builds_claude_extractor():
    ex = make_extractor(Settings(engine_mode="live", anthropic_api_key="sk-test", _env_file=None))
    assert isinstance(ex, ClaudeExtractor) and ex.model == "claude-haiku-5-5"


def test_live_mode_refuses_an_extract_model_without_prices():
    s = Settings(engine_mode="live", anthropic_api_key="sk-test", extract_model="claude-opus-5-5", _env_file=None)
    with pytest.raises(ValueError, match="No prices for the model 'claude-opus-5-5' in app/pricing.py"):
        make_extractor(s)
    with pytest.raises(ValueError, match="No prices for the model 'claude-opus-5-5'"):
        ClaudeExtractor(fake_client([]), model="claude-opus-5-5")  # también scripts.eval_extraction, que lo construye
    assert isinstance(make_extractor(s.model_copy(update={"engine_mode": "replay"})), NullExtractor)
