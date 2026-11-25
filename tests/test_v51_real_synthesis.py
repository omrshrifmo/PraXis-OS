"""PraXis OS v5.1 — Commercial Closure Tests (Real AI Synthesis, Self-Healing, Sidecar & WAL Backups)."""

from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path
from typing import Any

from praxis_command.api_v4 import handle_v4_get, handle_v4_write
from praxis_forge.factory_runner import FactoryRunner, _safe_workspace_path, _stop_preview
from praxis_os.backup_manager import (
    create_backup,
    get_backup_file_path,
    list_backups,
    restore_backup,
)
from praxis_os.db import PraxisDB

REPO_ROOT = Path(__file__).resolve().parent.parent


class _MockHandler:
    def __init__(self) -> None:
        self.status = 0
        self.body: Any = None

    def _send_json(self, status: int, data: Any) -> None:
        self.status = status
        self.body = data


def test_path_traversal_blocked_in_factory_runner(tmp_path: Path):
    assert _safe_workspace_path(tmp_path, "../outside.py") is None
    assert _safe_workspace_path(tmp_path, "/etc/passwd") is None
    assert _safe_workspace_path(tmp_path, "src/ok.py") == (tmp_path / "src" / "ok.py").resolve()


def test_real_bifrost_ai_synthesis_and_arbitrary_self_healing_loop(tmp_path: Path):
    db = PraxisDB(tmp_path / "v51.db")
    proj_dir = tmp_path / "custom_calc"

    calls: list[str] = []

    def fake_bifrost_infer(prompt: str, sys_prompt: str = "") -> dict[str, Any]:
        calls.append(prompt)
        if "Return ONLY valid JSON: {\"files\":" in prompt:
            # Synthesize a custom app WITH an intentional logic bug (returns 0 instead of 42)
            return {
                "provider": "mock-groq",
                "text": json.dumps(
                    {
                        "files": [
                            {
                                "path": "calc.py",
                                "content": "def compute_answer():\n    return 0\n",
                            },
                            {
                                "path": "test_calc.py",
                                "content": "from calc import compute_answer\n\ndef test_answer():\n    assert compute_answer() == 42\n",
                            },
                        ],
                        "test_command": "pytest -q",
                        "preview_command": "",
                    }
                ),
            }
        # Self-heal call triggered by AssertionError: assert 0 == 42
        assert "42" in prompt or "AssertionError" in prompt
        return {
            "provider": "mock-groq",
            "text": json.dumps(
                {
                    "patches": [
                        {
                            "path": "calc.py",
                            "content": "def compute_answer():\n    return 42\n",
                        }
                    ],
                    "explanation": "Fixed compute_answer() to return 42 instead of 0.",
                }
            ),
        }

    runner = FactoryRunner(db=db, ai_infer_fn=fake_bifrost_infer, prefer_cli=False)
    planned = runner.create_and_plan_run(
        intent="Build a custom calculator returning 42",
        title="Custom Calc 42",
        target_dir=str(proj_dir),
    )
    assert planned["ok"] is True
    run_id = planned["run"]["id"]

    res = runner.approve_and_run(run_id)
    try:
        assert res["ok"] is True
        assert res["synthesis_mode"] == "bifrost_ai:mock-groq"
        assert res["run"]["heal_attempts"] == 1
        assert res["run"]["status"] == "awaiting_ship"
        assert (proj_dir / "calc.py").read_text(encoding="utf-8").strip().endswith("return 42")
        assert len(calls) == 2  # 1 synthesis call + 1 self-heal call
        assert "Fixed compute_answer() to return 42" in json.dumps(res["run"]["spec"])
        steps = db.list_factory_steps(run_id)
        assert any("bifrost_ai:mock-groq" in s["title"] for s in steps)
        assert any("Fixed compute_answer() to return 42" in s["title"] for s in steps)
    finally:
        _stop_preview(run_id)


def test_online_sqlite_wal_backup_retention_and_restore(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "live.db"
    backups_dir = tmp_path / "backups"
    monkeypatch.setenv("PRAXIS_DB_PATH", str(db_file))
    monkeypatch.setenv("PRAXIS_BACKUPS_DIR", str(backups_dir))

    db = PraxisDB(db_file)
    db.set_setting("smoke_key", "before_restore")

    # Create 9 backups -> rolling retention keeps 7
    created_names = []
    for _ in range(9):
        b = create_backup(db_path=db_file, keep=7)
        assert b["ok"] is True
        created_names.append(b["name"])

    listed = list_backups()
    assert listed["count"] == 7
    first_backup = listed["backups"][0]["name"]
    assert get_backup_file_path(first_backup) is not None
    assert get_backup_file_path("../evil.db") is None

    # Mutate DB then restore from backup
    db.set_setting("smoke_key", "mutated_value")
    assert db.get_setting("smoke_key") == "mutated_value"

    restored = restore_backup(first_backup, db_path=db_file)
    assert restored["ok"] is True and restored["integrity_check"] == "ok"
    conn = sqlite3.connect(str(db_file))
    val = conn.execute("SELECT value FROM system_settings WHERE key = 'smoke_key'").fetchone()[0]
    conn.close()
    assert val == "before_restore"

    # Verify HTTP API handlers for backups
    h = _MockHandler()
    assert handle_v4_get(h, "/api/v4/system/backups", "") is True
    assert h.status == 200 and len(h.body["backups"]) >= 1
    assert handle_v4_write(h, "POST", "/api/v4/system/backups/create", {}) is True
    assert h.status == 200 and h.body["ok"] is True


def test_sidecar_and_updater_packaging_configs():
    tauri_conf = json.loads((REPO_ROOT / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    assert tauri_conf["bundle"]["externalBin"] == ["binaries/praxis-sidecar"]
    assert "updater" in tauri_conf["plugins"]

    cargo_toml = (REPO_ROOT / "src-tauri" / "Cargo.toml").read_text(encoding="utf-8")
    assert "tauri-plugin-shell" in cargo_toml
    assert "tauri-plugin-updater" in cargo_toml

    main_rs = (REPO_ROOT / "src-tauri" / "src" / "main.rs").read_text(encoding="utf-8")
    assert "tauri_plugin_shell" in main_rs
    assert "tauri_plugin_updater" in main_rs
    assert 'sidecar("praxis-sidecar")' in main_rs

    ci = (REPO_ROOT / ".github" / "workflows" / "build-desktop.yml").read_text(encoding="utf-8")
    assert "scripts/build_sidecar.py" in ci
    assert (REPO_ROOT / "src" / "praxis_command" / "sidecar_main.py").exists()
    assert (REPO_ROOT / "scripts" / "build_sidecar.py").exists()
    # Clean syntax check of build_sidecar.py
    proc = subprocess.run(["python3", "-m", "py_compile", str(REPO_ROOT / "scripts" / "build_sidecar.py")])
    assert proc.returncode == 0
    assert tauri_conf["bundle"].get("createUpdaterArtifacts") is True
    assert bool(tauri_conf["plugins"]["updater"].get("pubkey"))


def test_bifrost_execute_inference_uses_keyring_and_hf_token(tmp_path: Path, monkeypatch):
    from praxis_mind.router import BifrostRouter
    from praxis_os.secrets_store import set_secret

    monkeypatch.setenv("PRAXIS_SECRETS_DIR", str(tmp_path / "sec"))
    for k in (
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "GROQ_API_KEY",
        "MISTRAL_API_KEY",
        "CEREBRAS_API_KEY",
        "OPENROUTER_API_KEY",
        "GITHUB_TOKEN",
        "HF_TOKEN",
        "HUGGING_FACE_HUB_TOKEN",
    ):
        monkeypatch.delenv(k, raising=False)

    set_secret("huggingface_token", "hf_keyring_test_token")
    router = BifrostRouter()
    captured: list[tuple[str, str]] = []

    def fake_openai(endpoint: str, api_key: str, model: str, prompt: str, sys_prompt: str, timeout: float) -> str:
        captured.append((endpoint, api_key))
        return '{"ok": true}'

    monkeypatch.setattr(router, "_call_openai_compatible", fake_openai)
    res = router.execute_inference("hello", timeout=2.0)
    assert res["status"] == "SUCCESS"
    assert res["provider"] == "huggingface-inference"
    assert captured == [("https://router.huggingface.co/v1/chat/completions", "hf_keyring_test_token")]


def test_sidecar_main_aegis_tick_runs_cleanly(tmp_path: Path, monkeypatch):
    from praxis_command.sidecar_main import run_aegis_tick

    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "sidecar.db"))
    monkeypatch.setenv("PRAXIS_BACKUPS_DIR", str(tmp_path / "backups"))
    db = PraxisDB(tmp_path / "sidecar.db")
    res = run_aegis_tick(db=db)
    assert res["ok"] is True
    assert res["backup_created"] is True
