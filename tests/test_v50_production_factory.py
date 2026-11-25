"""PraXis OS v5.0 — Production Factory, GitHub, Hugging Face, Keyring & Low-Spec Hardware Tests."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from typing import Any

from praxis_command.api_v4 import handle_v4_get, handle_v4_write
from praxis_forge.factory_runner import _stop_preview
from praxis_os.hardware_profile import detect_hardware, get_runtime_profile, set_runtime_profile
from praxis_os.secrets_store import delete_secret, get_secret, list_secret_keys, set_secret

REPO_ROOT = Path(__file__).resolve().parent.parent


class _MockHandler:
    def __init__(self) -> None:
        self.status = 0
        self.body: Any = None

    def _send_json(self, status: int, data: Any) -> None:
        self.status = status
        self.body = data


def _get(h: _MockHandler, path: str, qs: str = "") -> tuple[int, Any]:
    assert handle_v4_get(h, path, qs) is True
    return h.status, h.body


def _write(h: _MockHandler, method: str, path: str, payload: dict[str, Any] | None = None) -> tuple[int, Any]:
    assert handle_v4_write(h, method, path, payload or {}) is True
    return h.status, h.body


def test_secrets_store_encrypted_roundtrip(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_SECRETS_DIR", str(tmp_path / "sec"))
    res = set_secret("github_oauth_token", "gho_test_secret_123")
    assert res["ok"] is True
    assert get_secret("github_oauth_token") == "gho_test_secret_123"
    assert "github_oauth_token" in list_secret_keys()
    # Encrypted file on disk must NOT contain plaintext token
    enc_raw = (tmp_path / "sec" / "secrets.enc").read_bytes()
    assert b"gho_test_secret_123" not in enc_raw
    assert delete_secret("github_oauth_token")["deleted"] is True
    assert get_secret("github_oauth_token") == ""


def test_hardware_profile_detection_and_override(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "hw.db"))
    hw = detect_hardware()
    assert hw["cpu_cores"] >= 1
    assert hw["ram_total_gb"] > 0
    assert hw["recommended_profile"] in ("ultra_lite", "balanced", "full")

    h = _MockHandler()
    st, prof = _get(h, "/api/v4/system/profile")
    assert st == 200 and prof["active_profile"] in ("ultra_lite", "balanced", "full")

    st, updated = _write(h, "PUT", "/api/v4/system/profile", {"profile_id": "ultra_lite"})
    assert st == 200 and updated["active_profile"] == "ultra_lite"
    assert get_runtime_profile()["spec"]["daemon_ram_target_mb"] == 40
    assert set_runtime_profile("balanced")["active_profile"] == "balanced"


def test_real_end_to_end_factory_run_build_test_preview_ship_and_undo(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "factory.db"))
    h = _MockHandler()
    proj_dir = tmp_path / "my_real_app"

    # 1. Plan & isolate git repo + branch
    st, planned = _write(
        h,
        "POST",
        "/api/v4/factory/runs",
        {
            "title": "Real Demo Service",
            "intent": "Expose a health JSON endpoint",
            "target_dir": str(proj_dir),
            "stack_hint": "python-web",
        },
    )
    assert st == 201 and planned["ok"] is True
    run_id = planned["run"]["id"]
    assert (proj_dir / ".git").exists()
    assert (proj_dir / "PRODUCT_SPEC.json").exists()

    # 2. Approve -> Build real files -> Run real pytest -> Start live preview server
    st, built = _write(h, "POST", f"/api/v4/factory/runs/{run_id}/approve", {})
    try:
        assert st == 200 and built["ok"] is True
        assert built["run"]["status"] == "awaiting_ship"
        assert (proj_dir / "app" / "main.py").exists()
        assert (proj_dir / "tests" / "test_app.py").exists()

        preview_url = built["run"]["preview_url"]
        assert preview_url.startswith("http://127.0.0.1:")
        with urllib.request.urlopen(preview_url + "health", timeout=3.0) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            assert payload["status"] == "ok"

        st, prev_info = _get(h, f"/api/v4/factory/runs/{run_id}/preview")
        assert st == 200 and prev_info["preview_alive"] is True

        # 3. Ship -> merge to main + tag + register maintenance check
        st, shipped = _write(h, "POST", f"/api/v4/factory/runs/{run_id}/ship", {"tag_name": "v0.1.0"})
        assert st == 200 and shipped["ok"] is True
        assert shipped["run"]["status"] == "shipped"

        # 4. Undo -> reset branch cleanly
        st, undone = _write(h, "POST", f"/api/v4/factory/runs/{run_id}/undo", {})
        assert st == 200 and undone["run"]["status"] == "rolled_back"
    finally:
        _stop_preview(run_id)


def test_github_and_huggingface_routes_wire_cleanly(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "conn.db"))
    monkeypatch.setenv("PRAXIS_SECRETS_DIR", str(tmp_path / "sec"))
    h = _MockHandler()

    st, gh = _get(h, "/api/v4/github/status")
    assert st == 200 and "gh_installed" in gh

    st, hf = _get(h, "/api/v4/huggingface/status")
    assert st == 200 and "cache_size_mb" in hf

    st, hw_models = _get(h, "/api/v4/huggingface/models/search", "q=qwen2.5&max_ram_gb=4")
    assert st == 200 and "models" in hw_models
