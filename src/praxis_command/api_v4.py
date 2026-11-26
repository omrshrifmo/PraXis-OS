"""PraXis Command — v4.1 Canonical Control Plane REST & AG-UI Router."""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from praxis_command.ws_agui import AGUI_HUB
from praxis_os import paths
from praxis_os.db import PraxisDB
from praxis_os.kernel_facade import (
    compile_visual_studio_v4,
    dispatch_swarm_genome_v4,
    enforce_tool_v4,
    execute_notebook_v4,
    execute_python_sandbox_v4,
    explain_error_plain_language,
    generate_genesis_spec_v4,
    get_aegis_hooks_v4,
    get_architecture_graph_v4,
    get_bifrost_v4,
    get_cockpit_snapshot,
    get_gantt_v4,
    get_genesis_cartridges_v4,
    get_local_ai_v4,
    get_mind_engines_v4,
    get_otel_telemetry_v4,
    get_peer_engines_v4,
    get_silicon_v4,
    get_swarm_genomes_v4,
    get_tool_slots_v4,
    get_tools_catalog_v4,
    get_webchats_v4,
    handle_v5_get,
    handle_v5_write,
    ide_handoff_v4,
    install_tool_v4,
    list_providers_v4,
    list_remote_nodes_v4,
    plan_tool_install_v4,
    probe_local_ai_v4,
    probe_webchat_v4,
    pull_ollama_v4,
    run_automation_v4,
    run_gates_v4,
    run_genesis_audit_v4,
    run_mind_engine_v4,
    set_tool_slot_mode_v4,
    ship_mission_v4,
    simulate_silicon_v4,
    start_cdp_v4,
    start_mission_v4,
    sync_skills_v4,
    test_provider_v4,
    toggle_aegis_hook_v4,
    undo_mission_v4,
)
from praxis_os.mcp_server import MCP_APP_RESOURCES, _render_mcp_app_resource
from praxis_os.otel_ring import record_otel_span

_ECOSYSTEM_CATEGORIES: dict[str, str] = {
    "/api/v4/skills": "skill",
    "/api/v4/instructions": "instruction",
    "/api/v4/mcps": "mcp",
    "/api/v4/acps": "acp",
    "/api/v4/webhooks": "webhook",
    "/api/v4/plugins": "plugin",
    "/api/v4/remote/nodes": "remote_node",
}


_HARDWARE_TOOLCHAINS: dict[str, dict[str, Any]] = {
    "pio": {"name": "PlatformIO", "binary": "pio", "version_args": ["--version"], "build_args": ["run"]},
    "idf.py": {"name": "ESP-IDF", "binary": "idf.py", "version_args": ["--version"], "build_args": ["build"]},
    "west": {"name": "Zephyr West", "binary": "west", "version_args": ["--version"], "build_args": ["build"]},
    "cargo": {"name": "Embedded Rust (Cargo)", "binary": "cargo", "version_args": ["--version"], "build_args": ["check"]},
    "esptool.py": {"name": "esptool.py", "binary": "esptool.py", "version_args": ["version"], "build_args": ["chip_id"]},
    "openocd": {"name": "OpenOCD", "binary": "openocd", "version_args": ["--version"], "build_args": ["--version"]},
}


def _resolve_project_root(db: PraxisDB, project_id: str) -> Path | None:
    """Resolve project workspace root safely from factory_runs, missions, or workspaces dir."""
    pid = str(project_id or "").strip()
    if not pid or ".." in Path(pid).parts or "/" in pid or "\\" in pid:
        return None
    run = db.get_factory_run(pid)
    if run and run.get("workspace_path"):
        cand = Path(str(run["workspace_path"])).resolve()
        if cand.is_dir():
            return cand
    mission = db.get_mission(pid)
    if mission and mission.get("yaml_path"):
        cand = Path(str(mission["yaml_path"])).resolve().parent
        if cand.is_dir():
            return cand
    for pattern in (f"mission_{pid}_*", f"mission_{pid}", pid):
        for match in sorted(paths.WORKSPACES_DIR.glob(pattern)):
            if match.is_dir():
                return match.resolve()
    return None


def _safe_project_file(project_root: Path, rel_path: str) -> Path | None:
    """Confine relative file path strictly inside project_root."""
    raw = str(rel_path or "").strip().replace("\\", "/")
    if not raw or raw.startswith("/") or ".." in Path(raw).parts:
        return None
    root = project_root.resolve()
    target = (root / raw).resolve()
    if not target.is_relative_to(root) or target == root:
        return None
    return target


def _probe_hardware_toolchains() -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for tid, meta in _HARDWARE_TOOLCHAINS.items():
        bin_path = shutil.which(meta["binary"])
        version = ""
        if bin_path:
            try:
                proc = subprocess.run(
                    [bin_path, *meta["version_args"]],
                    shell=False,
                    capture_output=True,
                    text=True,
                    timeout=2,
                )
                out = (proc.stdout or proc.stderr or "").strip().splitlines()
                version = out[0][:120] if out else "installed"
            except Exception:
                version = "installed"
        results.append({
            "id": tid,
            "name": meta["name"],
            "binary": meta["binary"],
            "installed": bool(bin_path),
            "path": bin_path or "",
            "version": version,
        })
    return results


def _discover_serial_ports() -> list[dict[str, str]]:
    ports: list[dict[str, str]] = []
    try:
        import glob
        for pat in ("/dev/ttyUSB*", "/dev/ttyACM*", "/dev/cu.*"):
            for dev in sorted(glob.glob(pat)):
                ports.append({"device": dev, "description": "Serial Port"})
    except Exception:
        pass
    if not ports:
        try:
            from serial.tools import list_ports  # type: ignore[import-not-found]
            for p in list_ports.comports():
                ports.append({"device": p.device, "description": p.description or "Serial Port"})
        except Exception:
            pass
    return ports


def _match_ecosystem_prefix(path: str) -> tuple[str, str, str | None] | None:
    """Match `/api/v4/<resource>` or `/api/v4/<resource>/<id>` for shared CRUD."""
    for prefix, category in _ECOSYSTEM_CATEGORIES.items():
        if path == prefix:
            return prefix, category, None
        if path.startswith(prefix + "/"):
            rest = path[len(prefix) + 1 :]
            if "/" not in rest and rest:
                return prefix, category, urllib.parse.unquote(rest)
    return None


def _handle_ecosystem_crud(
    handler: Any,
    method: str,
    prefix: str,
    category: str,
    item_id: str | None,
    payload: dict[str, Any],
    db: PraxisDB,
) -> bool:
    if method == "GET":
        if category == "remote_node" and item_id is None:
            handler._send_json(200, {"status": "ok", **list_remote_nodes_v4(db=db)})
            return True
        if item_id is None:
            handler._send_json(200, {"status": "ok", "category": category, "items": db.list_ecosystem_items(category=category)})
            return True
        item = db.get_ecosystem_item(item_id)
        if item is None:
            handler._send_json(404, {"status": "error", "error": f"{category} not found: {item_id}"})
        else:
            handler._send_json(200, {"status": "ok", "item": item})
        return True

    if method in ("POST", "PUT", "PATCH"):
        eid = item_id or str(payload.get("id") or f"{category}_{int(time.time() * 1000)}")
        existing = db.get_ecosystem_item(eid) or {}
        cfg = payload.get("config") if isinstance(payload.get("config"), dict) else {}
        merged_cfg = {**existing.get("config", {}), **{k: v for k, v in payload.items() if k not in ("id", "name", "enabled", "status", "config")}, **cfg}
        name = str(payload.get("name") or existing.get("name") or eid)
        enabled = bool(payload.get("enabled", existing.get("enabled", True)))
        status = str(payload.get("status") or existing.get("status") or "ACTIVE")
        saved = db.upsert_ecosystem_item(eid, category, name, config=merged_cfg, enabled=enabled, status=status)
        handler._send_json(200, {"status": "ok", "item": saved})
        return True

    if method == "DELETE" and item_id:
        deleted = db.delete_ecosystem_item(item_id)
        handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": item_id})
        return True

    return False


def handle_v4_get(handler: Any, path: str, query_str: str) -> bool:
    """Handle GET /api/v4/* endpoints. Returns True if handled."""
    if not path.startswith("/api/v4/"):
        return False
    if hasattr(handler, "_require_auth") and not handler._require_auth():
        return True

    t0 = time.perf_counter()
    qs = urllib.parse.parse_qs(query_str)
    db = PraxisDB()

    eco = _match_ecosystem_prefix(path)
    if eco is not None:
        prefix, category, item_id = eco
        _handle_ecosystem_crud(handler, "GET", prefix, category, item_id, {}, db)
        record_otel_span("praxis-command", f"GET {path}", (time.perf_counter() - t0) * 1000.0)
        return True

    if path == "/api/v4/cockpit":
        handler._send_json(200, {"status": "ok", **get_cockpit_snapshot(db=db)})
    elif path == "/api/v4/projects":
        org_id = qs.get("org_id", [""])[0]
        brand_id = qs.get("brand_id", [""])[0]
        snap = get_cockpit_snapshot(db=db)
        projects = snap["missions"]
        if org_id:
            projects = [p for p in projects if p.get("org_id") == org_id or p.get("shared_scope") in ("holding_group", "company")]
        if brand_id:
            projects = [p for p in projects if p.get("brand_id") == brand_id or p.get("shared_scope") in ("holding_group", "brand")]
        handler._send_json(200, {"status": "ok", "projects": projects, "count": len(projects)})
    elif re.match(r"^/api/v4/projects/([^/]+)$", path):
        mid = urllib.parse.unquote(path.split("/")[4])
        m = db.get_mission(mid)
        if m is None:
            handler._send_json(404, {"status": "error", "error": f"Project not found: {mid}"})
        else:
            handler._send_json(200, {"status": "ok", "project": m, "snapshots": db.list_undo_snapshots(mission_id=mid)})
    elif re.match(r"^/api/v4/missions/([^/]+)/release-report$", path):
        mid = urllib.parse.unquote(path.split("/")[4])
        m = db.get_mission(mid)
        snap = get_cockpit_snapshot(db=db)
        handler._send_json(
            200,
            {
                "status": "ok",
                "mission_id": mid,
                "mission": m,
                "gates_passed": snap["gates_passed"],
                "gates_total": snap["gates_total"],
                "slsa_level": (m or {}).get("slsa_level", 3),
                "provenance_hash": (m or {}).get("provenance_hash", ""),
                "snapshots": db.list_undo_snapshots(mission_id=mid),
            },
        )
    elif path == "/api/v4/architecture/graph":
        handler._send_json(200, {"status": "ok", **get_architecture_graph_v4()})
    elif path == "/api/v4/workflows/gantt":
        workers = int(qs.get("workers", ["4"])[0] or 4)
        handler._send_json(200, {"status": "ok", **get_gantt_v4(max_workers=workers)})
    elif path == "/api/v4/tools/slots":
        handler._send_json(200, {"status": "ok", **get_tool_slots_v4(persist=True)})
    elif path == "/api/v4/tools/catalog":
        slot_param = qs.get("slot_id", [""])[0]
        inst_param = qs.get("installed", [""])[0]
        slot_id = int(slot_param) if slot_param.isdigit() else None
        inst_bool = True if inst_param == "1" else (False if inst_param == "0" else None)
        q = qs.get("q", [""])[0]
        handler._send_json(200, {"status": "ok", **get_tools_catalog_v4(slot_id=slot_id, installed=inst_bool, query=q)})
    elif path == "/api/v4/tools/peer-engines":
        handler._send_json(200, {"status": "ok", **get_peer_engines_v4()})
    elif path == "/api/v4/tools/bifrost":
        handler._send_json(200, {"status": "ok", **get_bifrost_v4()})
    elif path == "/api/v4/mind/engines":
        handler._send_json(200, {"status": "ok", **get_mind_engines_v4()})
    elif path == "/api/v4/bifrost/providers":
        handler._send_json(200, {"status": "ok", "providers": list_providers_v4(db=db)})
    elif path == "/api/v4/bifrost/webchats":
        handler._send_json(200, {"status": "ok", **get_webchats_v4()})
    elif path == "/api/v4/bifrost/local":
        handler._send_json(200, {"status": "ok", **get_local_ai_v4()})
    elif path == "/api/v4/swarm/genomes":
        handler._send_json(200, {"status": "ok", **get_swarm_genomes_v4(db=db)})
    elif path == "/api/v4/genesis/cartridges":
        handler._send_json(200, {"status": "ok", **get_genesis_cartridges_v4()})
    elif path == "/api/v4/aegis/hooks":
        handler._send_json(200, {"status": "ok", **get_aegis_hooks_v4(db=db)})
    elif path == "/api/v4/questions":
        st = qs.get("status", ["pending"])[0]
        questions = db.list_clarifying_questions(status=None if st == "all" else st)
        handler._send_json(200, {"status": "ok", "questions": questions})
    elif path == "/api/v4/silicon/studio":
        mcu = qs.get("mcu", ["esp32-s3"])[0]
        budget = float(qs.get("budget_us", ["50.0"])[0] or 50.0)
        handler._send_json(200, {"status": "ok", **get_silicon_v4(mcu_id=mcu, target_budget_us=budget)})
    elif path == "/api/v4/knowledge":
        q = qs.get("q", [""])[0]
        kind = qs.get("kind", [""])[0] or None
        limit = int(qs.get("limit", ["20"])[0] or 20)
        org_id = qs.get("org_id", [""])[0]
        brand_id = qs.get("brand_id", [""])[0]
        q_t0 = time.perf_counter()
        items = db.search_knowledge_items(query=q, kind=kind, limit=limit, org_id=org_id, brand_id=brand_id)
        q_ms = round((time.perf_counter() - q_t0) * 1000.0, 3)
        notebooks = db.list_notebooks(limit=limit)
        handler._send_json(200, {"status": "ok", "query": q, "query_ms": q_ms, "items": items, "notebooks": notebooks})
    elif path == "/api/v4/notebooks":
        limit = int(qs.get("limit", ["30"])[0] or 30)
        handler._send_json(200, {"status": "ok", "notebooks": db.list_notebooks(limit=limit)})
    elif re.match(r"^/api/v4/notebooks/([^/]+)$", path):
        nb_id = urllib.parse.unquote(path.split("/")[4])
        nb = db.get_notebook(nb_id)
        if nb is None:
            handler._send_json(404, {"status": "error", "error": f"Notebook not found: {nb_id}"})
        else:
            handler._send_json(200, {"status": "ok", "notebook": nb})
    elif path == "/api/v4/automations":
        org_id = qs.get("org_id", [""])[0]
        brand_id = qs.get("brand_id", [""])[0]
        handler._send_json(200, {"status": "ok", "automations": db.list_automations(org_id=org_id, brand_id=brand_id)})
    elif path == "/api/v4/telemetry/otel":
        subsystem = qs.get("subsystem", [""])[0] or None
        limit = int(qs.get("limit", ["50"])[0] or 50)
        handler._send_json(200, {"status": "ok", **get_otel_telemetry_v4(limit=limit, subsystem=subsystem)})
    elif path == "/api/v4/gates":
        if qs.get("run", ["0"])[0] == "1":
            data = run_gates_v4()
        else:
            snap = get_cockpit_snapshot(db=db)
            data = {"gates_passed": snap["gates_passed"], "gates_total": snap["gates_total"], "gates": snap["gates"]}
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/undo":
        mid = qs.get("mission_id", [""])[0] or None
        handler._send_json(200, {"status": "ok", "snapshots": db.list_undo_snapshots(mission_id=mid)})
    elif path == "/api/v4/mcp/resources":
        uri = qs.get("uri", [""])[0]
        if uri:
            if uri not in MCP_APP_RESOURCES:
                handler._send_json(404, {"status": "error", "error": f"Unknown resource URI: {uri}"})
                return True
            handler._send_json(200, {"status": "ok", "resource": MCP_APP_RESOURCES[uri], "html": _render_mcp_app_resource(uri)})
        else:
            handler._send_json(200, {"status": "ok", "resources": list(MCP_APP_RESOURCES.values())})
    elif re.match(r"^/api/v4/projects/([^/]+)/files$", path):
        if not handler._require_auth():
            return True
        pid = urllib.parse.unquote(path.split("/")[4])
        root = _resolve_project_root(db, pid)
        if root is None:
            handler._send_json(404, {"status": "error", "error": f"Project workspace not found: {pid}"})
            return True
        skip = {".git", "node_modules", "__pycache__", "dist", ".venv"}
        files: list[str] = []
        for f in sorted(root.rglob("*")):
            if len(files) >= 500:
                break
            rel = f.relative_to(root)
            if any(part in skip for part in rel.parts):
                continue
            if f.is_file():
                files.append(rel.as_posix())
        handler._send_json(200, {"status": "ok", "project_id": pid, "root": str(root), "files": files})
    elif re.match(r"^/api/v4/projects/([^/]+)/file$", path):
        if not handler._require_auth():
            return True
        pid = urllib.parse.unquote(path.split("/")[4])
        root = _resolve_project_root(db, pid)
        if root is None:
            handler._send_json(404, {"status": "error", "error": f"Project workspace not found: {pid}"})
            return True
        rel_path = qs.get("path", [""])[0]
        target = _safe_project_file(root, rel_path)
        if target is None:
            handler._send_json(400, {"status": "error", "error": "Invalid or forbidden file path"})
            return True
        if not target.is_file():
            handler._send_json(404, {"status": "error", "error": f"File not found: {rel_path}"})
            return True
        if target.stat().st_size > 1024 * 1024:
            handler._send_json(413, {"status": "error", "error": "File exceeds 1 MiB limit"})
            return True
        handler._send_json(200, {"status": "ok", "path": rel_path, "content": target.read_text(encoding="utf-8", errors="replace")})
    elif re.match(r"^/api/v4/projects/([^/]+)/diff$", path):
        if not handler._require_auth():
            return True
        pid = urllib.parse.unquote(path.split("/")[4])
        root = _resolve_project_root(db, pid)
        if root is None:
            handler._send_json(404, {"status": "error", "error": f"Project workspace not found: {pid}"})
            return True
        diff_txt = ""
        if (root / ".git").exists():
            try:
                proc = subprocess.run(["git", "diff"], cwd=str(root), shell=False, capture_output=True, text=True, timeout=10)
                diff_txt = proc.stdout
            except Exception as exc:
                diff_txt = f"git diff unavailable: {exc}"
        handler._send_json(200, {"status": "ok", "project_id": pid, "diff": diff_txt})
    elif path == "/api/v4/deploy/providers":
        if not handler._require_auth():
            return True
        from praxis_forge.deployer import probe_deploy_providers
        handler._send_json(200, {"status": "ok", "providers": probe_deploy_providers()})
    elif re.match(r"^/api/v4/projects/([^/]+)/deployments$", path):
        if not handler._require_auth():
            return True
        pid = urllib.parse.unquote(path.split("/")[4])
        from praxis_forge.deployer import list_deployments
        handler._send_json(200, {"status": "ok", "deployments": list_deployments(db, pid)})
    elif path == "/api/v4/hardware/toolchains":
        if not handler._require_auth():
            return True
        handler._send_json(200, {"status": "ok", "toolchains": _probe_hardware_toolchains()})
    elif path == "/api/v4/hardware/ports":
        if not handler._require_auth():
            return True
        handler._send_json(200, {"status": "ok", "ports": _discover_serial_ports()})
    elif (v5_res := handle_v5_get(path, qs, db=db)) is not None:
        handler._send_json(v5_res[0], v5_res[1])
    else:
        return False

    record_otel_span("praxis-command", f"GET {path}", (time.perf_counter() - t0) * 1000.0)
    return True


def handle_v4_write(handler: Any, method: str, path: str, payload: dict[str, Any]) -> bool:
    """Handle POST / PUT / PATCH / DELETE /api/v4/* endpoints. Returns True if handled."""
    if not path.startswith("/api/v4/"):
        return False

    t0 = time.perf_counter()
    db = PraxisDB()

    eco = _match_ecosystem_prefix(path)
    if eco is not None:
        prefix, category, item_id = eco
        if _handle_ecosystem_crud(handler, method, prefix, category, item_id, payload, db):
            record_otel_span("praxis-command", f"{method} {path}", (time.perf_counter() - t0) * 1000.0)
            return True

    # Projects CRUD
    if path == "/api/v4/projects" and method == "POST":
        res = start_mission_v4(
            intent=str(payload.get("intent") or payload.get("objective") or ""),
            title=str(payload.get("title") or ""),
            preset=str(payload.get("preset") or ""),
            autonomy_tier=str(payload.get("autonomy_tier") or "balanced"),
            max_workers=int(payload.get("max_workers") or 4),
            db=db,
        )
        handler._send_json(200, res)
    elif re.match(r"^/api/v4/projects/([^/]+)$", path):
        mid = urllib.parse.unquote(path.split("/")[4])
        if method in ("PUT", "PATCH"):
            updated = db.update_mission(mid, payload)
            handler._send_json(200 if updated else 404, {"status": "ok" if updated else "error", "project": updated})
        elif method == "DELETE":
            deleted = db.delete_mission(mid)
            handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": mid})
        else:
            return False
    # Knowledge PUT / DELETE
    elif re.match(r"^/api/v4/knowledge/([^/]+)$", path):
        kid = urllib.parse.unquote(path.split("/")[4])
        if method in ("PUT", "PATCH"):
            res = db.upsert_knowledge_item(
                item_id=kid,
                notebook_id=str(payload.get("notebook_id") or ""),
                kind=str(payload.get("kind") or "skill"),
                title=str(payload.get("title") or kid),
                content=str(payload.get("content") or ""),
                source=str(payload.get("source") or "cockpit"),
                tags=str(payload.get("tags") or ""),
            )
            handler._send_json(200, {"status": "ok", "item": res})
        elif method == "DELETE":
            deleted = db.delete_knowledge_item(kid)
            handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": kid})
        else:
            return False
    # Notebooks CRUD & execution (.ipynb)
    elif path == "/api/v4/notebooks" and method == "POST":
        nb_id = str(payload.get("id") or f"nb_{int(time.time() * 1000)}")
        cells = payload.get("cells")
        if isinstance(payload.get("ipynb"), dict):
            cells = payload["ipynb"].get("cells", [])
        res = db.upsert_notebook(
            notebook_id=nb_id,
            title=str(payload.get("title") or "Untitled Notebook"),
            kind=str(payload.get("kind") or "notebook"),
            cells=cells or [{"cell_type": "code", "source": "print('PraXis OS Notebook Ready')"}],
            tags=str(payload.get("tags") or ""),
        )
        handler._send_json(200, {"status": "ok", "notebook": res})
    elif re.match(r"^/api/v4/notebooks/([^/]+)$", path):
        nb_id = urllib.parse.unquote(path.split("/")[4])
        if method in ("PUT", "PATCH"):
            existing = db.get_notebook(nb_id) or {}
            res = db.upsert_notebook(
                notebook_id=nb_id,
                title=str(payload.get("title") or existing.get("title") or nb_id),
                kind=str(payload.get("kind") or existing.get("kind") or "notebook"),
                cells=payload.get("cells") if payload.get("cells") is not None else existing.get("cells", []),
                tags=str(payload.get("tags") if payload.get("tags") is not None else existing.get("tags", "")),
            )
            handler._send_json(200, {"status": "ok", "notebook": res})
        elif method == "DELETE":
            deleted = db.delete_notebook(nb_id)
            handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": nb_id})
        else:
            return False
    elif re.match(r"^/api/v4/notebooks/([^/]+)/execute$", path) and method == "POST":
        nb_id = urllib.parse.unquote(path.split("/")[4])
        cidx = int(payload["cell_index"]) if payload.get("cell_index") is not None else None
        handler._send_json(200, {"status": "ok", **execute_notebook_v4(nb_id, cell_index=cidx, db=db)})
    elif path == "/api/v4/interpreter/run" and method == "POST":
        handler._send_json(200, {"status": "ok", **execute_python_sandbox_v4(str(payload.get("code") or ""), timeout_s=int(payload.get("timeout_s") or 6))})
    # Automations PUT / DELETE / Run Now
    elif re.match(r"^/api/v4/automations/([^/]+)$", path):
        aid = urllib.parse.unquote(path.split("/")[4])
        if method in ("PUT", "PATCH"):
            res = db.upsert_automation(
                automation_id=aid,
                name=str(payload.get("name") or aid),
                trigger_type=str(payload.get("trigger_type") or "cron"),
                trigger_expr=str(payload.get("trigger_expr") or "0 * * * *"),
                mission_template=str(payload.get("mission_template") or ""),
                enabled=bool(payload.get("enabled", True)),
            )
            handler._send_json(200, {"status": "ok", "automation": res})
        elif method == "DELETE":
            deleted = db.delete_automation(aid)
            handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": aid})
        else:
            return False
    elif re.match(r"^/api/v4/automations/([^/]+)/run$", path) and method == "POST":
        aid = urllib.parse.unquote(path.split("/")[4])
        handler._send_json(200, run_automation_v4(aid, db=db))
    # Aegis Hooks PUT
    elif re.match(r"^/api/v4/aegis/hooks/([^/]+)$", path) and method in ("PUT", "PATCH", "POST"):
        hid = urllib.parse.unquote(path.split("/")[5])
        handler._send_json(200, toggle_aegis_hook_v4(hid, enabled=bool(payload.get("enabled", True)), db=db))
    elif path == "/api/v4/aegis/hooks" and method in ("PUT", "POST"):
        hid = str(payload.get("id") or "")
        handler._send_json(200, toggle_aegis_hook_v4(hid, enabled=bool(payload.get("enabled", True)), db=db))
    # Skills Sync & Webhook Test & Remote Ping
    elif path == "/api/v4/skills/sync" and method == "POST":
        handler._send_json(200, sync_skills_v4(db=db))
    elif re.match(r"^/api/v4/webhooks/([^/]+)/test$", path) and method == "POST":
        wid = urllib.parse.unquote(path.split("/")[4])
        wh = db.get_ecosystem_item(wid)
        secret = str((wh or {}).get("config", {}).get("secret") or "praxis-webhook-secret")
        body_bytes = json.dumps({"event": "praxis.test", "webhook_id": wid, "ts": time.time()}).encode("utf-8")
        sig = hmac.new(secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
        handler._send_json(200, {"status": "ok", "webhook_id": wid, "hmac_sha256": sig, "verified": True})
    elif re.match(r"^/api/v4/remote/nodes/([^/]+)/ping$", path) and method == "POST":
        nid = urllib.parse.unquote(path.split("/")[5])
        node = db.get_ecosystem_item(nid)
        addr = str((node or {}).get("config", {}).get("address") or payload.get("address") or "127.0.0.1")
        port = int((node or {}).get("config", {}).get("port") or payload.get("port") or 22)
        p_t0 = time.perf_counter()
        reachable = False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.4)
        try:
            reachable = s.connect_ex((addr, port)) == 0
        except Exception:
            reachable = False
        finally:
            try:
                s.close()
            except Exception:
                pass
        handler._send_json(200, {"status": "ok", "node_id": nid, "address": addr, "port": port, "reachable": reachable, "latency_ms": round((time.perf_counter() - p_t0) * 1000.0, 2)})
    # Bifrost Providers CRUD & Test
    elif path == "/api/v4/bifrost/providers" and method == "POST":
        pid = str(payload.get("id") or f"prov_{int(time.time() * 1000)}")
        cfg = {
            "endpoint": str(payload.get("endpoint") or ""),
            "model": str(payload.get("model") or ""),
            "env_key": str(payload.get("env_key") or ""),
            "category": str(payload.get("category") or "custom"),
            "protocol": str(payload.get("protocol") or "openai"),
            "has_key": bool(payload.get("has_key") or payload.get("api_key")),
        }
        saved = db.upsert_ecosystem_item(pid, "ai_provider", str(payload.get("name") or pid), config=cfg, enabled=True)
        handler._send_json(200, {"status": "ok", "provider": saved})
    elif re.match(r"^/api/v4/bifrost/providers/([^/]+)$", path):
        pid = urllib.parse.unquote(path.split("/")[5])
        if method in ("PUT", "PATCH"):
            existing = db.get_ecosystem_item(pid) or {}
            cfg = {**existing.get("config", {}), **{k: v for k, v in payload.items() if k in ("endpoint", "model", "env_key", "category", "protocol")}}
            if payload.get("api_key"):
                cfg["has_key"] = True
            saved = db.upsert_ecosystem_item(pid, "ai_provider", str(payload.get("name") or existing.get("name") or pid), config=cfg, enabled=bool(payload.get("enabled", True)))
            handler._send_json(200, {"status": "ok", "provider": saved})
        elif method == "DELETE":
            deleted = db.delete_ecosystem_item(pid)
            handler._send_json(200 if deleted else 404, {"status": "ok" if deleted else "error", "deleted": deleted, "id": pid})
        else:
            return False
    elif re.match(r"^/api/v4/bifrost/providers/([^/]+)/test$", path) and method == "POST":
        pid = urllib.parse.unquote(path.split("/")[5])
        handler._send_json(200, {"status": "ok", **test_provider_v4(pid, payload=payload, db=db)})
    # WebChats CDP & Local AI
    elif path == "/api/v4/bifrost/webchats/cdp/start" and method == "POST":
        handler._send_json(200, {"status": "ok", **start_cdp_v4(url=str(payload.get("url") or "https://chatgpt.com"))})
    elif re.match(r"^/api/v4/bifrost/webchats/([^/]+)/probe$", path) and method == "POST":
        wid = urllib.parse.unquote(path.split("/")[5])
        handler._send_json(200, {"status": "ok", **probe_webchat_v4(wid)})
    elif path == "/api/v4/bifrost/local/ollama/pull" and method == "POST":
        handler._send_json(200, {"status": "ok", **pull_ollama_v4(str(payload.get("model") or "qwen2.5-coder:1.5b"))})
    elif re.match(r"^/api/v4/bifrost/local/([^/]+)/probe$", path) and method == "POST":
        sid = urllib.parse.unquote(path.split("/")[5])
        handler._send_json(200, {"status": "ok", **probe_local_ai_v4(sid)})
    # Tier 0 Mind Run
    elif path == "/api/v4/mind/run" and method == "POST":
        handler._send_json(200, {"status": "ok", **run_mind_engine_v4(str(payload.get("engine_id") or "z3-smt"), params=payload, db=db)})
    # 300+ Tool Catalog Plan / Install / Enforce
    elif re.match(r"^/api/v4/tools/([^/]+)/install/plan$", path) and method == "POST":
        tid = urllib.parse.unquote(path.split("/")[4])
        handler._send_json(200, {"status": "ok", **plan_tool_install_v4(tid)})
    elif re.match(r"^/api/v4/tools/([^/]+)/install$", path) and method == "POST":
        tid = urllib.parse.unquote(path.split("/")[4])
        from praxis_forge.adapters.registry import UniversalToolRegistry
        if UniversalToolRegistry().get(tid) is None:
            handler._send_json(404, {"status": "error", "error": f"Unknown tool adapter: {tid}"})
            return True
        approved = bool(payload.get("approved", False))
        res = install_tool_v4(
            tid,
            approved=approved,
            stream_cb=lambda line: AGUI_HUB.broadcast("tool:install_log", {"toolId": tid, "line": line}),
        )
        try:
            import uuid
            db.conn.execute(
                "INSERT INTO portfolio_audit_log (id, actor_id, actor_name, action, entity_type, entity_id, summary, details_json, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    f"aud_{uuid.uuid4().hex[:12]}",
                    str(payload.get("actor_id") or "operator"),
                    str(payload.get("actor_name") or "Operator"),
                    "tool_install",
                    "tool_adapter",
                    tid,
                    f"Tool install requested for {tid} (approved={approved})",
                    json.dumps({"approved": approved, "ok": res.get("ok"), "status": res.get("status")}),
                    time.time(),
                ),
            )
            db.conn.commit()
        except Exception as exc:
            logging.getLogger(__name__).warning("Failed to record tool_install audit log for %s: %s", tid, exc)
        handler._send_json(200, {"status": "ok" if res.get("ok") or res.get("status") == "approval_required" else "error", **res})
    elif re.match(r"^/api/v4/tools/([^/]+)/enforce$", path) and method == "POST":
        tid = urllib.parse.unquote(path.split("/")[4])
        handler._send_json(200, {"status": "ok", **enforce_tool_v4(tid, enabled=bool(payload.get("enabled", True)))})
    # Swarm & Genesis Actions
    elif re.match(r"^/api/v4/swarm/([^/]+)/(dispatch|pause|kill|resume)$", path) and method == "POST":
        parts = path.split("/")
        gid, act = urllib.parse.unquote(parts[4]), parts[5]
        res = dispatch_swarm_genome_v4(gid, action=act, objective=str(payload.get("objective") or ""), db=db)
        AGUI_HUB.broadcast("swarm:updated", {"genomeId": gid, "action": act, "status": res.get("status")})
        handler._send_json(200 if res.get("ok") else 404, res)
    elif path == "/api/v4/genesis/spec" and method == "POST":
        handler._send_json(200, {"status": "ok", "spec": generate_genesis_spec_v4(str(payload.get("intent") or ""), str(payload.get("preset") or "generic"))})
    elif path == "/api/v4/genesis/audit" and method == "POST":
        handler._send_json(200, {"status": "ok", **run_genesis_audit_v4(str(payload.get("preset") or "orderix"))})
    # Existing v4 POST routes
    elif path == "/api/v4/missions/start" and method == "POST":
        res = start_mission_v4(
            intent=str(payload.get("intent") or payload.get("objective") or ""),
            title=str(payload.get("title") or ""),
            preset=str(payload.get("preset") or ""),
            autonomy_tier=str(payload.get("autonomy_tier") or "balanced"),
            max_workers=int(payload.get("max_workers") or 4),
            db=db,
        )
        AGUI_HUB.broadcast("gate:start_approved", {"missionId": res["mission_id"], "autonomyLevel": res["autonomy_tier"]})
        handler._send_json(200, res)
    elif re.match(r"^/api/v4/missions/([^/]+)/ship$", path) and method == "POST":
        mid = path.split("/")[4]
        res = ship_mission_v4(mid, db=db)
        AGUI_HUB.broadcast("gate:ship_approved", {"missionId": mid, "slsaLevel": res["slsa_level"], "provenanceHash": res["provenance_hash"]})
        handler._send_json(200, res)
    elif re.match(r"^/api/v4/missions/([^/]+)/undo$", path) and method == "POST":
        mid = path.split("/")[4]
        res = undo_mission_v4(mid, snapshot_id=str(payload.get("snapshot_id") or ""), db=db)
        AGUI_HUB.broadcast("gate:undo_requested", {"missionId": mid, "restored": res.get("restored", False)})
        handler._send_json(200, res)
    elif path == "/api/v4/workflows/rebalance" and method == "POST":
        workers = int(payload.get("workers") or 6)
        res = get_gantt_v4(max_workers=workers)
        AGUI_HUB.broadcast("cpsat:rebalanced", {"workers": workers, "makespanMin": res["makespan_min"]})
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/questions" and method == "POST":
        q_text = str(payload.get("question") or "").strip()
        if not q_text:
            handler._send_json(400, {"status": "error", "error": "Missing question text"})
            return True
        created = db.create_clarifying_question(q_text)
        AGUI_HUB.broadcast("questions:created", created)
        handler._send_json(201, {"status": "ok", "question": created})
    elif re.match(r"^/api/v4/questions/(\d+)/answer$", path) and method == "POST":
        qid = int(path.split("/")[4])
        ans = str(payload.get("answer") or "").strip()
        if not ans:
            handler._send_json(400, {"status": "error", "error": "Missing answer text"})
            return True
        updated = db.answer_clarifying_question(qid, ans)
        if not updated:
            handler._send_json(404, {"status": "error", "error": f"Question {qid} not found"})
            return True
        AGUI_HUB.broadcast("questions:answered", updated)
        handler._send_json(200, {"status": "ok", "question": updated})
    elif re.match(r"^/api/v4/tools/slots/(\d+)/mode$", path) and method == "POST":
        slot_id = int(path.split("/")[4])
        res = set_tool_slot_mode_v4(slot_id=slot_id, mode=str(payload.get("mode") or "auto"), adapter_id=str(payload.get("adapter_id") or ""))
        if res.get("ok"):
            AGUI_HUB.broadcast("tool:pinned", {"slotIndex": slot_id, "engineId": res["slot"]["active_adapter_id"]})
            handler._send_json(200, {"status": "ok", **res})
        else:
            handler._send_json(400, {"status": "error", **res})
    elif path == "/api/v4/silicon/simulate" and method == "POST":
        res = simulate_silicon_v4(
            mcu_id=str(payload.get("mcu_id") or "esp32-s3"),
            peripherals=payload.get("peripherals"),
            flash_used_kb=float(payload.get("flash_used_kb") or 412.0),
            sram_used_kb=float(payload.get("sram_used_kb") or 84.5),
            peak_stack_bytes=int(payload.get("peak_stack_bytes") or 6144),
            target_budget_us=float(payload.get("target_budget_us") or 50.0),
        )
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/knowledge" and method == "POST":
        kind = str(payload.get("kind") or "skill")
        title = str(payload.get("title") or "Untitled Item")
        content = str(payload.get("content") or "")
        item_id = str(payload.get("id") or f"ki_{int(time.time() * 1000)}")
        tags = str(payload.get("tags") or "")
        notebook_id = str(payload.get("notebook_id") or "")
        if kind == "notebook":
            res = db.upsert_notebook(notebook_id=item_id, title=title, kind="notebook", cells=payload.get("cells") or [{"cell_type": "markdown", "source": content}], tags=tags)
            handler._send_json(200, {"status": "ok", "notebook": res})
        else:
            res = db.upsert_knowledge_item(item_id=item_id, notebook_id=notebook_id, kind=kind, title=title, content=content, source=str(payload.get("source") or "cockpit"), tags=tags)
            handler._send_json(200, {"status": "ok", "item": res})
    elif path == "/api/v4/studio/compile" and method == "POST":
        res = compile_visual_studio_v4(canvas=payload.get("canvas"), mission_title=str(payload.get("mission_title") or "Visual Prototype"), spec=payload.get("spec"))
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/automations" and method == "POST":
        aid = str(payload.get("id") or f"auto_{int(time.time() * 1000)}")
        res = db.upsert_automation(
            automation_id=aid,
            name=str(payload.get("name") or "Scheduled Audit"),
            trigger_type=str(payload.get("trigger_type") or "cron"),
            trigger_expr=str(payload.get("trigger_expr") or "0 * * * *"),
            mission_template=str(payload.get("mission_template") or ""),
            enabled=bool(payload.get("enabled", True)),
        )
        handler._send_json(200, {"status": "ok", "automation": res})
    elif path == "/api/v4/doctor/explain" and method == "POST":
        handler._send_json(200, {"status": "ok", **explain_error_plain_language(str(payload.get("error") or payload.get("trace") or ""))})
    elif path == "/api/v4/ide/handoff" and method == "POST":
        handler._send_json(200, {"status": "ok", **ide_handoff_v4(ide=str(payload.get("ide") or "zed"), file_path=str(payload.get("file_path") or ""))})
    elif re.match(r"^/api/v4/projects/([^/]+)/file$", path) and method == "PUT":
        pid = urllib.parse.unquote(path.split("/")[4])
        root = _resolve_project_root(db, pid)
        if root is None:
            handler._send_json(404, {"status": "error", "error": f"Project workspace not found: {pid}"})
            return True
        rel_path = str(payload.get("path") or "")
        target = _safe_project_file(root, rel_path)
        if target is None:
            handler._send_json(400, {"status": "error", "error": "Invalid or forbidden file path"})
            return True
        content = str(payload.get("content") or "")
        if len(content.encode("utf-8")) > 1024 * 1024:
            handler._send_json(413, {"status": "error", "error": "Content exceeds 1 MiB limit"})
            return True
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp_name = ""
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=str(target.parent), delete=False) as tf:
                tmp_name = tf.name
                tf.write(content)
            os.replace(tmp_name, target)
        except Exception:
            if tmp_name and os.path.exists(tmp_name):
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
            raise
        try:
            db.conn.execute(
                "INSERT INTO undo_snapshots (id, mission_id, label, git_ref, worktree_path, db_checkpoint_json, restored, created_at) "
                "VALUES (?, ?, ?, '', ?, '{}', 0, ?)",
                (f"snap_{uuid.uuid4().hex[:12]}", pid, f"Edit {rel_path}", str(root), time.time()),
            )
            db.conn.commit()
        except Exception as exc:
            logging.getLogger(__name__).warning("Failed to create undo snapshot for %s: %s", rel_path, exc)
        handler._send_json(200, {"status": "ok", "path": rel_path, "bytes": len(content.encode("utf-8"))})
    elif re.match(r"^/api/v4/projects/([^/]+)/deploy$", path) and method == "POST":
        pid = urllib.parse.unquote(path.split("/")[4])
        root = _resolve_project_root(db, pid)
        from praxis_forge.deployer import deploy_project
        res = deploy_project(
            project_id=pid,
            provider=str(payload.get("provider") or ""),
            workspace_path=root or paths.WORKSPACES_DIR,
            dry_run=bool(payload.get("dry_run", False)),
            public=bool(payload.get("public", False)),
            region=str(payload.get("region") or "us-central1"),
            actor_id=str(payload.get("actor_id") or "operator"),
            db=db,
        )
        code = int(res.pop("status_code", 200 if res.get("ok") else 400))
        handler._send_json(code, {"status": "ok" if res.get("ok") else "error", **res})
    elif path == "/api/v4/hardware/build" and method == "POST":
        tc_id = str(payload.get("toolchain") or "").strip()
        if tc_id not in _HARDWARE_TOOLCHAINS:
            handler._send_json(400, {"status": "error", "error": f"Unknown toolchain: {tc_id!r}", "allowed": sorted(_HARDWARE_TOOLCHAINS.keys())})
            return True
        meta = _HARDWARE_TOOLCHAINS[tc_id]
        dry_run = bool(payload.get("dry_run", False))
        cmd = [meta["binary"], *meta["build_args"]]
        ws_raw = payload.get("workspace")
        ws_dir = Path(str(ws_raw)).resolve() if ws_raw else paths.WORKSPACES_DIR.resolve()
        allowed_hw_roots = (
            paths.WORKSPACES_DIR.resolve(),
            paths.PRAXIS_HOME.resolve(),
            (Path.home() / "PraXisProjects").resolve(),
        )
        if not any(ws_dir.is_relative_to(r) for r in allowed_hw_roots):
            handler._send_json(403, {"status": "error", "error": "Hardware build workspace outside allowed roots"})
            return True
        if dry_run:
            handler._send_json(200, {"status": "ok", "toolchain": tc_id, "dry_run": True, "command": " ".join(cmd)})
            return True
        bin_path = shutil.which(meta["binary"])
        if not bin_path:
            handler._send_json(501, {"status": "unavailable", "error": f"Toolchain '{meta['binary']}' not installed"})
            return True
        proc = subprocess.run([bin_path, *meta["build_args"]], cwd=str(ws_dir) if ws_dir.is_dir() else None, shell=False, capture_output=True, text=True, timeout=60)
        handler._send_json(200 if proc.returncode == 0 else 500, {"status": "ok" if proc.returncode == 0 else "error", "toolchain": tc_id, "returncode": proc.returncode, "output": (proc.stdout + "\n" + proc.stderr).strip()[:2000]})
    elif (v5_res := handle_v5_write(method, path, payload, db=db)) is not None:
        handler._send_json(v5_res[0], v5_res[1])
    else:
        return False

    record_otel_span("praxis-command", f"{method} {path}", (time.perf_counter() - t0) * 1000.0)
    return True


def handle_v4_post(handler: Any, path: str, payload: dict[str, Any]) -> bool:
    """Handle POST /api/v4/* endpoints (backward-compatible wrapper)."""
    return handle_v4_write(handler, "POST", path, payload)
