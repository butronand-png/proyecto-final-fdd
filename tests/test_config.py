import pytest
from pydantic import ValidationError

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
    Settings(_env_file=None, environment="prod", secret_key="x" * 32, admin_password="pw", contact_email="a@b.mx")

def test_prod_requires_contact_email():
    prod = dict(_env_file=None, environment="prod", secret_key="x" * 32, admin_password="pw")
    with pytest.raises(ValidationError, match="contact_email is required in prod"):
        Settings(**prod)
    with pytest.raises(ValidationError, match="contact_email is required in prod"):
        Settings(**prod, contact_email="   ")
    Settings(_env_file=None, contact_email="")  # en desarrollo puede faltar

def test_failed_validation_does_not_echo_the_values():
    """El texto del error acaba en los registros del contenedor: no debe llevar los valores recibidos.

    Pydantic abrevia el diccionario de entrada (deja ver su principio y su final), así que cada caso lleva pocos
    campos para que el valor que se vigila quede a la vista si el error lo repite.
    """
    with pytest.raises(ValidationError) as err:  # falta admin_password
        Settings(_env_file=None, environment="prod", secret_key="x" * 21 + "TAIL-OF-KEY",
                 anthropic_api_key="sk-fake-TAIL-OF-API-KEY")
    assert "admin_password is required in prod" in str(err.value)
    assert "TAIL-OF-KEY" not in str(err.value) and "TAIL-OF-API-KEY" not in str(err.value)
    with pytest.raises(ValidationError) as err:  # llave corta
        Settings(_env_file=None, environment="prod", secret_key="short-key")
    assert "secret_key must be at least 32 characters" in str(err.value)
    assert "short-key" not in str(err.value)
    with pytest.raises(ValidationError) as err:  # llave por omisión
        Settings(_env_file=None, environment="prod", admin_password="pw-fake")
    assert "secret_key must be at least 32 characters" in str(err.value)
    assert "pw-fake" not in str(err.value)
