"""Archivos de la publicación: compose.yaml, Caddyfile, los scripts de cron, .env.example y el README.

Ninguna prueba corre Docker. compose.yaml se lee como YAML (PyYAML llega con uvicorn[standard]) y el Caddyfile como
texto. Los scripts de bash corren con un `docker` falso al frente del PATH, que anota sus argumentos, uno por línea,
imprime FAKE_DOCKER_STDOUT y sale con FAKE_DOCKER_EXIT.
"""
from __future__ import annotations

import gzip
import os
import re
import subprocess
import time
from datetime import date
from pathlib import Path

import psycopg
import pytest
import yaml

from app.config import DEFAULT_SECRET_KEY

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
LOG_ROTATION = {"driver": "json-file", "options": {"max-size": "10m", "max-file": "3"}}
FORBIDDEN = ("quitafuentes", "jen" + "ga", "get recommended", "perplexity")
NOT_AFFILIATED = "Not affiliated with or endorsed by Anthropic."
DAY_MIN = 24 * 60
FAKE_DOCKER = """#!/bin/sh
printf '%s\\n' "$@" >> "$FAKE_DOCKER_LOG"
printf '%s' "$FAKE_DOCKER_STDOUT"
exit "$FAKE_DOCKER_EXIT"
"""


def _compose() -> dict:
    return yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))


def _caddyfile() -> str:
    """El Caddyfile sin comentarios, sin sangría y sin líneas en blanco."""
    lines = (line.split("#", 1)[0].strip() for line in (ROOT / "Caddyfile").read_text(encoding="utf-8").splitlines())
    return "\n".join(line for line in lines if line)


def _readme() -> str:
    return (ROOT / "README.md").read_text(encoding="utf-8")


def _aged(path: Path, minutes: float) -> Path:
    path.write_bytes(b"an older backup")
    then = time.time() - minutes * 60
    os.utime(path, (then, then))
    return path


@pytest.fixture
def run_script(tmp_path):
    """Corre `scripts/<nombre>` con el `docker` falso. Devuelve el resultado y los argumentos que recibió docker."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "docker").write_text(FAKE_DOCKER)
    (bin_dir / "docker").chmod(0o755)
    log = tmp_path / "docker-args"

    def run(name: str, *, stdout: str = "", exit_code: int = 0, backup_dir: Path | None = None):
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "FAKE_DOCKER_LOG": str(log),
               "FAKE_DOCKER_STDOUT": stdout, "FAKE_DOCKER_EXIT": str(exit_code)}
        if backup_dir is not None:
            env["BACKUP_DIR"] = str(backup_dir)
        result = subprocess.run([str(SCRIPTS / name)], env=env, capture_output=True, text=True, timeout=30)
        return result, (log.read_text().splitlines() if log.exists() else [])

    return run


# --- compose.yaml ---

def test_web_has_no_command_so_the_dockerfile_flags_hold():
    """El CMD del Dockerfile lleva --no-access-log y --ws none (lo revisa test_web_public.py). Un `command:` en compose
    lo reemplazaría sin aviso, y la IP en claro de cada visitante volvería a los registros."""
    assert "command" not in _compose()["services"]["web"]


def test_web_trusts_forwarded_for_because_only_caddy_reaches_it():
    """Detrás de Caddy, uvicorn ve la IP de Caddy: los límites por IP compartirían un solo contador. Con
    FORWARDED_ALLOW_IPS="*" toma la del X-Forwarded-For, que Caddy reescribe; es seguro mientras ningún servicio,
    salvo Caddy, publique puertos fuera de 127.0.0.1."""
    services = _compose()["services"]
    assert services["web"]["environment"]["FORWARDED_ALLOW_IPS"] == "*"
    for name, service in services.items():
        if name != "caddy":
            assert all(str(port).startswith("127.0.0.1:") for port in service.get("ports", [])), name


def test_caddy_runs_only_with_the_prod_profile():
    compose = _compose()
    caddy = compose["services"]["caddy"]
    assert caddy["image"] == "caddy:2-alpine" and caddy["profiles"] == ["prod"]
    assert [name for name, s in compose["services"].items() if "profiles" in s] == ["caddy"]
    # Compose interpola todos los servicios, también los de un perfil apagado: un ${DOMAIN:?...} rompería el
    # `docker compose up` de desarrollo, donde no hay DOMAIN (`docker compose config -q` falla con él).
    assert caddy["environment"]["DOMAIN"] == "${DOMAIN:-localhost}"
    assert ":?" not in (ROOT / "compose.yaml").read_text(encoding="utf-8")
    assert sorted(caddy["ports"]) == ["443:443", "443:443/udp", "80:80"]
    assert caddy["depends_on"] == ["web"]
    # Los certificados viven en /data: sin volumen, cada reinicio los pediría de nuevo a la autoridad.
    assert sorted(caddy["volumes"]) == ["./Caddyfile:/etc/caddy/Caddyfile:ro", "caddy_config:/config",
                                        "caddy_data:/data"]
    assert {"pgdata", "caddy_data", "caddy_config"} <= set(compose["volumes"])


def test_every_service_rotates_its_logs_and_restarts():
    for name, service in _compose()["services"].items():
        assert service.get("logging") == LOG_ROTATION, name
        assert service.get("restart") == "unless-stopped", name


# --- Caddyfile ---

def test_caddyfile_serves_the_domain_from_web():
    text = _caddyfile()
    assert text.startswith("{$DOMAIN} {\n") and text.endswith("\n}")
    assert {"reverse_proxy web:8000", "encode gzip"} <= set(text.splitlines())


def test_caddyfile_caps_the_body_and_sets_the_security_headers():
    """FastAPI lee el cuerpo de un formulario antes de revisar la sesión, y web tiene 512 MB: Caddy corta en 1 MB."""
    text = _caddyfile()
    assert "request_body {\nmax_size 1MB\n}" in text
    headers = re.search(r"^header \{\n(.*?)\n\}$", text, re.M | re.S)
    assert headers and headers.group(1).splitlines() == [
        'Strict-Transport-Security "max-age=31536000"',
        'X-Content-Type-Options "nosniff"',
        'X-Frame-Options "DENY"',
        "Content-Security-Policy \"frame-ancestors 'none'\"",
        'Referrer-Policy "no-referrer"',
    ]


def test_caddyfile_handles_errors_so_caddy_never_logs_the_request():
    """Sin handle_errors, cada 502 (reinicio de web, arranque) queda en el log de Caddy con remote_ip, User-Agent y el
    URI completo, incluido /r/{token}. Un error manejado se registra en DEBUG, debajo del nivel por omisión."""
    text = _caddyfile()
    assert re.search(r'^handle_errors \{\nrespond "\{err\.status_code\} \{err\.status_text\}" \{err\.status_code\}\n\}$',
                     text, re.M)
    assert "log" not in {line.split()[0] for line in text.splitlines()}  # ni access log: no hay IP que guardar


def test_caddyfile_trusts_no_proxy():
    """Sin trusted_proxies, Caddy reemplaza el X-Forwarded-For que mande el cliente; por eso web puede creerle."""
    assert "trusted_proxies" not in _caddyfile()


# --- scripts/backup.sh ---

def test_backup_writes_todays_dump_gzipped_and_readable_only_by_its_owner(tmp_path, run_script):
    backups = tmp_path / "backups"
    dump = "-- PostgreSQL database dump\nCREATE TABLE waitlist (email text);\n"
    result, calls = run_script("backup.sh", stdout=dump, backup_dir=backups)
    assert result.returncode == 0, result.stderr
    assert calls == ["compose", "exec", "-T", "db", "pg_dump", "-U", "app", "app"]
    (backup,) = backups.iterdir()  # ningún temporal se queda
    assert backup.name == f"app-{date.today():%Y-%m-%d}.sql.gz"
    assert gzip.decompress(backup.read_bytes()).decode() == dump
    assert backup.stat().st_mode & 0o777 == 0o600  # el volcado lleva los correos de la lista de espera
    assert str(backup) in result.stdout


def test_backup_deletes_the_backups_older_than_seven_days_and_nothing_else(tmp_path, run_script):
    """El aviso de privacidad promete que lo borrado sale de los respaldos en 7 días. El de hace una semana se va
    aunque haya terminado unos minutos más tarde en el día; los recientes y los archivos ajenos (dpkg también guarda
    los suyos en /var/backups) se quedan."""
    backups = tmp_path / "backups"
    backups.mkdir()
    _aged(backups / "app-eight-days-ago.sql.gz", 8 * DAY_MIN)
    _aged(backups / "app-a-week-ago.sql.gz", 7 * DAY_MIN - 5)
    _aged(backups / "app-six-days-ago.sql.gz", 6 * DAY_MIN)
    _aged(backups / "dpkg.status.0", 30 * DAY_MIN)
    result, _ = run_script("backup.sh", stdout="dump", backup_dir=backups)
    assert result.returncode == 0, result.stderr
    assert sorted(p.name for p in backups.iterdir()) == sorted(
        [f"app-{date.today():%Y-%m-%d}.sql.gz", "app-six-days-ago.sql.gz", "dpkg.status.0"])


def test_a_failed_dump_leaves_no_backup_and_keeps_the_old_ones(tmp_path, run_script):
    backups = tmp_path / "backups"
    backups.mkdir()
    _aged(backups / "app-eight-days-ago.sql.gz", 8 * DAY_MIN)
    result, _ = run_script("backup.sh", stdout="-- PostgreSQL database dump, cut short", exit_code=1,
                           backup_dir=backups)
    assert result.returncode != 0
    assert [p.name for p in backups.iterdir()] == ["app-eight-days-ago.sql.gz"]


# --- scripts/purge_waitlist.sh ---

def test_purge_runs_psql_and_prints_how_many_rows_it_deleted(run_script):
    result, calls = run_script("purge_waitlist.sh", stdout="DELETE 3\n")
    assert result.returncode == 0, result.stderr
    assert calls == ["compose", "exec", "-T", "db", "psql", "-U", "app", "app", "-v", "ON_ERROR_STOP=1", "-c",
                     "DELETE FROM waitlist WHERE consent_at < now() - interval '12 months'"]
    assert "deleted 3 waitlist entries" in result.stdout


def test_purge_fails_loudly_when_psql_fails(run_script):
    result, _ = run_script("purge_waitlist.sh", exit_code=1)
    assert result.returncode != 0 and "deleted" not in result.stdout


@pytest.mark.db
async def test_the_purge_statement_deletes_only_consents_older_than_twelve_months(store, run_script):
    """La sentencia que manda el script, tal cual, contra el esquema real."""
    for email in ("old@example.com", "recent@example.com"):
        await store.add_waitlist(email=email, company=None, consent_text="ok", ip_hash=None)
    _, calls = run_script("purge_waitlist.sh", stdout="DELETE 1\n")
    statement = calls[calls.index("-c") + 1]
    async with await psycopg.AsyncConnection.connect(store.dsn, autocommit=True) as conn:
        await conn.execute("UPDATE waitlist SET consent_at = now() - interval '13 months' WHERE email = 'old@example.com'")
        await conn.execute("UPDATE waitlist SET consent_at = now() - interval '11 months' "
                           "WHERE email = 'recent@example.com'")
        assert (await conn.execute(statement)).rowcount == 1
        rows = await (await conn.execute("SELECT email FROM waitlist")).fetchall()
    assert rows == [("recent@example.com",)]


# --- .env.example ---

def test_env_example_names_the_domain_and_holds_no_secrets():
    pairs = [line.split("=", 1) for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    values = dict(pairs)
    assert len(values) == len(pairs)  # sin llaves repetidas
    assert values["DOMAIN"] == ""
    assert values["ANTHROPIC_API_KEY"] == values["ADMIN_PASSWORD"] == values["CONTACT_EMAIL"] == ""
    assert values["SECRET_KEY"] == DEFAULT_SECRET_KEY and values["ENGINE_MODE"] == "replay"


# --- README.md ---

def test_readme_is_safe_to_publish():
    text = _readme()
    assert not [word for word in FORBIDDEN if word in text.lower()]
    assert re.search(r"/(?:Users|home)/\w", text) is None  # ninguna ruta local de una máquina
    assert NOT_AFFILIATED in "\n".join(text.splitlines()[:10])


def test_readme_arco_commands_pass_the_address_as_a_psql_variable_not_in_a_shell_string():
    """El correo lo escribe la persona: dentro de un -c "..." de bash, $(...), comillas invertidas y $var se expanden
    como root. Va como variable de psql, leída con read y entregada por stdin (psql no sustituye variables en -c)."""
    section = _readme().split("\n## Privacy requests (ARCO)", 1)[1].split("\n## ", 1)[0]
    assert "-c \"" not in section and "lower('person" not in section
    assert "read -r -p" in section
    for statement in ("SELECT", "UPDATE", "DELETE"):
        assert re.search(rf"^{statement} .*lower\(:'email'\)", section, re.M), statement
    runs = [line for line in section.splitlines() if "<<'SQL'" in line]
    assert len(runs) >= 4 and all('-v email="$email"' in line for line in runs)
    assert "ON_ERROR_STOP=1" in section


def test_readme_live_study_rebuilds_the_images_first():
    """Las imágenes locales pueden ser de un commit viejo: un worker sin la guarda de modo gastaría con código anterior."""
    section = _readme().split("### Running the CRM study", 1)[1].split("\n## ", 1)[0]
    assert "docker compose up -d --build" in section
    assert re.search(r"docker compose up -d(?! --build)", section) is None


def test_readme_says_the_proxy_log_holds_no_visitor_data():
    bullet = _readme().split("The web app writes no access log", 1)[1].split("\n", 1)[0]
    assert "Caddy" in bullet and "handle_errors" in bullet


def test_readme_covers_every_script_and_ends_with_the_spanish_summary():
    text = _readme()
    commands = ([f"scripts.{p.stem}" for p in SCRIPTS.glob("*.py") if p.stem != "__init__"]
                + [f"scripts/{p.name}" for p in SCRIPTS.glob("*.sh")])
    assert len(commands) >= 10 and [command for command in commands if command not in text] == []
    assert text.rindex("\n## ") == text.index("\n## Resumen en español")
