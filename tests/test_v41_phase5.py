"""Phase 5 Remediation & Zero-Stubs test suite for PraXis OS v4.1.0."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from praxis_command.api_v4 import handle_v4_get, handle_v4_write
from praxis_forge.adapters.registry import UniversalToolRegistry

REPO_ROOT = Path(__file__).resolve().parent.parent


class _MockHandler:
    def __init__(self) -> None:
        self.status = 0
        self.body: Any = None

    def _send_json(self, status: int, data: Any) -> None:
        self.status = status
        self.body = data


def _get(handler: _MockHandler, path: str, qs: str = "") -> tuple[int, Any]:
    ok = handle_v4_get(handler, path, qs)
    assert ok is True, f"GET {path} not handled"
    return handler.status, handler.body


def _write(handler: _MockHandler, method: str, path: str, payload: dict[str, Any] | None = None) -> tuple[int, Any]:
    ok = handle_v4_write(handler, method, path, payload or {})
    assert ok is True, f"{method} {path} not handled"
    return handler.status, handler.body


def test_tool_catalog_has_300_plus_adapters_and_safe_install_plan():
    reg = UniversalToolRegistry(REPO_ROOT / "config" / "capability_slots.yaml")
    catalog = reg.get_catalog()
    assert catalog["total_catalog"] >= 300
    assert len(catalog["tools"]) >= 300

    plan = reg.plan_install("hermes")
    assert plan["ok"] is True
    assert isinstance(plan["cmd"], list) and len(plan["cmd"]) >= 1

    # Must refuse execution when approved=False
    refused = reg.install_tool("hermes", approved=False)
    assert refused["ok"] is False
    assert "approv" in str(refused).lower()


def test_bifrost_cloud_webchat_local_and_mind_engines(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "praxis_test.db"))
    h = _MockHandler()
    st, providers = _get(h, "/api/v4/bifrost/providers")
    assert st == 200 and len(providers["providers"]) >= 10

    st, webchats = _get(h, "/api/v4/bifrost/webchats")
    assert st == 200 and len(webchats["webchats"]) == 12

    st, local_ai = _get(h, "/api/v4/bifrost/local")
    assert st == 200 and len(local_ai["servers"]) >= 5

    st, engines = _get(h, "/api/v4/mind/engines")
    assert st == 200 and len(engines["engines"]) >= 5

    st, res = _write(h, "POST", "/api/v4/mind/run", {"engine_id": "z3_smt", "workers": 4})
    assert st == 200 and res["engine_id"] == "z3_smt" and "result" in res


def test_projects_and_knowledge_full_crud_lifecycle(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "praxis_test.db"))
    h = _MockHandler()

    st, created = _write(
        h, "POST", "/api/v4/projects", {"title": "Phase5 Test", "objective": "Verify CRUD", "preset": "saas"}
    )
    assert st in (200, 201) and created["mission_id"]
    pid = created["mission_id"]

    st, detail = _get(h, f"/api/v4/projects/{pid}")
    assert st == 200 and detail["project"]["title"] == "Phase5 Test"

    st, updated = _write(h, "PUT", f"/api/v4/projects/{pid}", {"title": "Phase5 Updated", "status": "shipped"})
    assert st == 200 and updated["project"]["title"] == "Phase5 Updated"

    st, deleted = _write(h, "DELETE", f"/api/v4/projects/{pid}")
    assert st == 200 and deleted["deleted"] is True

    st, kb = _write(h, "POST", "/api/v4/knowledge", {"kind": "skill", "title": "WAL Check", "content": "ok"})
    assert st in (200, 201)
    kid = kb["item"]["id"]
    st, kb_up = _write(h, "PUT", f"/api/v4/knowledge/{kid}", {"title": "WAL Updated", "content": "ok2"})
    assert st == 200 and kb_up["item"]["title"] == "WAL Updated"
    st, kb_del = _write(h, "DELETE", f"/api/v4/knowledge/{kid}")
    assert st == 200 and kb_del["deleted"] is True


def test_jupyter_notebook_execution_and_code_interpreter(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "praxis_test.db"))
    h = _MockHandler()

    st, interp = _write(h, "POST", "/api/v4/interpreter/run", {"code": "print(6 * 7)"})
    assert st == 200 and interp["ok"] is True
    assert "42" in interp["stdout"]

    st, nb = _write(
        h,
        "POST",
        "/api/v4/notebooks",
        {"title": "Smoke NB", "cells": [{"cell_type": "code", "source": "print('nb_ok')"}]},
    )
    assert st in (200, 201)
    nb_id = nb["notebook"]["id"]
    st, nb_exec = _write(h, "POST", f"/api/v4/notebooks/{nb_id}/execute", {})
    assert st == 200 and nb_exec["ok"] is True
    assert "nb_ok" in str(nb_exec)

    st, nb_del = _write(h, "DELETE", f"/api/v4/notebooks/{nb_id}")
    assert st == 200 and nb_del["deleted"] is True


def test_ecosystem_integrations_swarm_genesis_aegis_and_remote(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PRAXIS_DB_PATH", str(tmp_path / "praxis_test.db"))
    h = _MockHandler()

    for endpoint in ("skills", "instructions", "mcps", "acps", "webhooks", "plugins", "remote/nodes"):
        st, created = _write(h, "POST", f"/api/v4/{endpoint}", {"name": f"test-{endpoint}", "enabled": True})
        assert st in (200, 201), f"Failed POST {endpoint}: {created}"
        item_id = created["item"]["id"]
        st, listed = _get(h, f"/api/v4/{endpoint}")
        rows = listed.get("items") if "items" in listed else listed.get("nodes", [])
        assert st == 200 and any(x["id"] == item_id for x in rows)
        st, up = _write(h, "PUT", f"/api/v4/{endpoint}/{item_id}", {"enabled": False})
        assert st == 200 and up["item"]["enabled"] is False
        st, rm = _write(h, "DELETE", f"/api/v4/{endpoint}/{item_id}")
        assert st == 200 and rm["deleted"] is True

    st, genomes = _get(h, "/api/v4/swarm/genomes")
    assert st == 200 and len(genomes["genomes"]) == 22

    st, carts = _get(h, "/api/v4/genesis/cartridges")
    assert st == 200 and len(carts["cartridges"]) >= 12

    st, hooks = _get(h, "/api/v4/aegis/hooks")
    assert st == 200 and len(hooks["hooks"]) == 5


def test_tauri_tray_sleep_mode_and_no_duplicate_manifest():
    main_rs = (REPO_ROOT / "src-tauri" / "src" / "main.rs").read_text(encoding="utf-8")
    assert "window.destroy()" in main_rs
    assert "WebviewWindowBuilder::from_config" in main_rs
    assert "prevent_exit()" in main_rs
    assert not (REPO_ROOT / "src" / "praxis_command" / "desktop" / "src-tauri").exists()
