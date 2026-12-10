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

@pytest.mark.parametrize(("values", "message", "watched"), (
    ({"secret_key": "x" * 21 + "TAIL-OF-KEY"}, "admin_password is required in prod", "TAIL-OF-KEY"),
    ({"anthropic_api_key": "sk-fake-TAIL-OF-API-KEY"}, "secret_key must be at least 32 characters", "TAIL-OF-API-KEY"),
    ({"secret_key": "short-key"}, "secret_key must be at least 32 characters", "short-key"),
    ({"admin_password": "pw-fake"}, "secret_key must be at least 32 characters", "pw-fake"),
), ids=("secret-key", "api-key", "short-key", "admin-password"))
def test_failed_validation_does_not_echo_the_values(values, message, watched):
    """El texto del error acaba en los registros del contenedor: no debe llevar los valores recibidos.

    Pydantic abrevia el diccionario de entrada (deja ver su principio y su final, con las llaves en el orden de los
    campos), así que cada caso lleva un solo valor vigilado y ese valor cierra el diccionario: sin
    `hide_input_in_errors` el error lo repetiría y la prueba fallaría. La llave de la API va sola porque, junto a
    `secret_key`, quedaba en la parte oculta y la prueba pasaba con la opción o sin ella.
    """
    with pytest.raises(ValidationError) as err:
        Settings(_env_file=None, environment="prod", **values)
    assert message in str(err.value)
    assert watched not in str(err.value)
