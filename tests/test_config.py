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
