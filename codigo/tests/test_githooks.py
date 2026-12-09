"""The pre-commit hook in githooks/ refuses what must never be published."""

import shutil
import subprocess
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parents[2] / "githooks"
EMAIL = "student@example.org"

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        return subprocess.run(
            ["git", "-c", f"core.hooksPath={HOOKS.as_posix()}", *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )

    git("init", "-q")
    git("config", "user.email", EMAIL)
    git("config", "user.name", "Student")
    git("config", "--add", "guard.private", "600 123 456")
    return tmp_path, git


def commit(repo, files):
    root, git = repo
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        git("add", "-f", name)
    return git("commit", "-q", "-m", "test")


def test_allows_ordinary_files(repo):
    result = commit(
        repo,
        {
            "codigo/src/a.py": "x = 1\n",
            "banco/sesiones/manifiesto.csv": "sesion\n",
            "herramientas/README.md": "SnapProcess\n",
            ".env.example": "OLLAMA_HOST=\n",
        },
    )
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "name",
    [
        "gestion/privado/anteproyecto.docx",
        "herramientas/SnapProcess/app.dll",
        "banco/sesiones/2026-12-02-humo/acciones.jsonl",
        "investigacion/bibliografia/pdf/clave.pdf",
        "investigacion/bibliografia/texto/clave.txt",
        "investigacion/bibliografia/pendientes/nuevo.pdf",
        "otra/carpeta/grabacion.zip",
        ".env",
        "codigo/.env.local",
        ".claude/settings.local.json",
        "setup.exe",
    ],
)
def test_refuses_forbidden_paths(repo, name):
    result = commit(repo, {name: "data\n"})
    assert result.returncode != 0
    assert name in result.stderr


@pytest.mark.parametrize(
    "text",
    [
        "token = 'ghp_" + "a" * 36 + "'\n",
        "-----BEGIN OPENSSH " + "PRIVATE KEY-----\n",
        "contacto: Student@Example.org\n",
        "telefono: 600 123 456\n",
    ],
)
def test_refuses_secrets_and_private_data(repo, text):
    result = commit(repo, {"notas.md": text})
    assert result.returncode != 0
    assert "pre-commit" in result.stderr
