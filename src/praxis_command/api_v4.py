"""PraXis Command — v4.0 Canonical Control Plane REST & AG-UI Router."""
from __future__ import annotations

import re
import time
import urllib.parse
from typing import Any

from praxis_command.ws_agui import AGUI_HUB
from praxis_os.db import PraxisDB
from praxis_os.kernel_facade import (
    compile_visual_studio_v4,
    explain_error_plain_language,
    get_architecture_graph_v4,
    get_bifrost_v4,
    get_cockpit_snapshot,
    get_gantt_v4,
    get_otel_telemetry_v4,
    get_peer_engines_v4,
    get_silicon_v4,
    get_tool_slots_v4,
    ide_handoff_v4,
    run_gates_v4,
    set_tool_slot_mode_v4,
    ship_mission_v4,
    simulate_silicon_v4,
    start_mission_v4,
    undo_mission_v4,
)
from praxis_os.mcp_server import MCP_APP_RESOURCES, _render_mcp_app_resource
from praxis_os.otel_ring import record_otel_span


def handle_v4_get(handler: Any, path: str, query_str: str) -> bool:
    """Handle GET /api/v4/* endpoints. Returns True if handled."""
    if not path.startswith("/api/v4/"):
        return False

    t0 = time.perf_counter()
    qs = urllib.parse.parse_qs(query_str)
    db = PraxisDB()

    if path == "/api/v4/cockpit":
        data = get_cockpit_snapshot(db=db)
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/architecture/graph":
        data = get_architecture_graph_v4()
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/workflows/gantt":
        workers = int(qs.get("workers", ["4"])[0] or 4)
        data = get_gantt_v4(max_workers=workers)
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/tools/slots":
        data = get_tool_slots_v4(persist=True)
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/tools/peer-engines":
        data = get_peer_engines_v4()
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/tools/bifrost":
        data = get_bifrost_v4()
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/silicon/studio":
        mcu = qs.get("mcu", ["esp32-s3"])[0]
        budget = float(qs.get("budget_us", ["50.0"])[0] or 50.0)
        data = get_silicon_v4(mcu_id=mcu, target_budget_us=budget)
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/knowledge":
        q = qs.get("q", [""])[0]
        kind = qs.get("kind", [""])[0] or None
        limit = int(qs.get("limit", ["20"])[0] or 20)
        q_t0 = time.perf_counter()
        items = db.search_knowledge_items(query=q, kind=kind, limit=limit)
        q_ms = round((time.perf_counter() - q_t0) * 1000.0, 3)
        notebooks = db.list_notebooks(limit=limit)
        handler._send_json(
            200,
            {
                "status": "ok",
                "query": q,
                "query_ms": q_ms,
                "items": items,
                "notebooks": notebooks,
            },
        )
    elif path == "/api/v4/automations":
        handler._send_json(200, {"status": "ok", "automations": db.list_automations()})
    elif path == "/api/v4/telemetry/otel":
        subsystem = qs.get("subsystem", [""])[0] or None
        limit = int(qs.get("limit", ["50"])[0] or 50)
        data = get_otel_telemetry_v4(limit=limit, subsystem=subsystem)
        handler._send_json(200, {"status": "ok", **data})
    elif path == "/api/v4/gates":
        if qs.get("run", ["0"])[0] == "1":
            data = run_gates_v4()
        else:
            snap = get_cockpit_snapshot(db=db)
            data = {
                "gates_passed": snap["gates_passed"],
                "gates_total": snap["gates_total"],
                "gates": snap["gates"],
            }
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
            handler._send_json(
                200,
                {
                    "status": "ok",
                    "resource": MCP_APP_RESOURCES[uri],
                    "html": _render_mcp_app_resource(uri),
                },
            )
        else:
            handler._send_json(200, {"status": "ok", "resources": list(MCP_APP_RESOURCES.values())})
    else:
        return False

    record_otel_span("praxis-command", f"GET {path}", (time.perf_counter() - t0) * 1000.0)
    return True


def handle_v4_post(handler: Any, path: str, payload: dict[str, Any]) -> bool:
    """Handle POST /api/v4/* endpoints. Returns True if handled."""
    if not path.startswith("/api/v4/"):
        return False

    t0 = time.perf_counter()
    db = PraxisDB()

    if path == "/api/v4/missions/start":
        res = start_mission_v4(
            intent=str(payload.get("intent") or payload.get("objective") or ""),
            title=str(payload.get("title") or ""),
            preset=str(payload.get("preset") or ""),
            autonomy_tier=str(payload.get("autonomy_tier") or "balanced"),
            max_workers=int(payload.get("max_workers") or 4),
            db=db,
        )
        AGUI_HUB.broadcast(
            "gate:start_approved",
            {"missionId": res["mission_id"], "autonomyLevel": res["autonomy_tier"]},
        )
        handler._send_json(200, res)
    elif re.match(r"^/api/v4/missions/([^/]+)/ship$", path):
        mid = path.split("/")[4]
        res = ship_mission_v4(mid, db=db)
        AGUI_HUB.broadcast(
            "gate:ship_approved",
            {
                "missionId": mid,
                "slsaLevel": res["slsa_level"],
                "provenanceHash": res["provenance_hash"],
            },
        )
        handler._send_json(200, res)
    elif re.match(r"^/api/v4/missions/([^/]+)/undo$", path):
        mid = path.split("/")[4]
        res = undo_mission_v4(mid, snapshot_id=str(payload.get("snapshot_id") or ""), db=db)
        AGUI_HUB.broadcast("gate:undo_requested", {"missionId": mid, "restored": res.get("restored", False)})
        handler._send_json(200, res)
    elif path == "/api/v4/workflows/rebalance":
        workers = int(payload.get("workers") or 6)
        res = get_gantt_v4(max_workers=workers)
        AGUI_HUB.broadcast("cpsat:rebalanced", {"workers": workers, "makespanMin": res["makespan_min"]})
        handler._send_json(200, {"status": "ok", **res})
    elif re.match(r"^/api/v4/tools/slots/(\d+)/mode$", path):
        slot_id = int(path.split("/")[4])
        mode = str(payload.get("mode") or "auto")
        adapter_id = str(payload.get("adapter_id") or "")
        res = set_tool_slot_mode_v4(slot_id=slot_id, mode=mode, adapter_id=adapter_id)
        if res.get("ok"):
            AGUI_HUB.broadcast("tool:pinned", {"slotIndex": slot_id, "engineId": res["slot"]["active_adapter_id"]})
            handler._send_json(200, {"status": "ok", **res})
        else:
            handler._send_json(400, {"status": "error", **res})
    elif path == "/api/v4/silicon/simulate":
        res = simulate_silicon_v4(
            mcu_id=str(payload.get("mcu_id") or "esp32-s3"),
            peripherals=payload.get("peripherals"),
            flash_used_kb=float(payload.get("flash_used_kb") or 412.0),
            sram_used_kb=float(payload.get("sram_used_kb") or 84.5),
            peak_stack_bytes=int(payload.get("peak_stack_bytes") or 6144),
            target_budget_us=float(payload.get("target_budget_us") or 50.0),
        )
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/knowledge":
        kind = str(payload.get("kind") or "skill")
        title = str(payload.get("title") or "Untitled Item")
        content = str(payload.get("content") or "")
        item_id = str(payload.get("id") or f"ki_{int(time.time() * 1000)}")
        tags = str(payload.get("tags") or "")
        notebook_id = str(payload.get("notebook_id") or "")
        if kind == "notebook":
            res = db.upsert_notebook(
                notebook_id=item_id,
                title=title,
                kind="notebook",
                cells=payload.get("cells") or [{"type": "markdown", "source": content}],
                tags=tags,
            )
            handler._send_json(200, {"status": "ok", "notebook": res})
        else:
            res = db.upsert_knowledge_item(
                item_id=item_id,
                notebook_id=notebook_id,
                kind=kind,
                title=title,
                content=content,
                source=str(payload.get("source") or "cockpit"),
                tags=tags,
            )
            handler._send_json(200, {"status": "ok", "item": res})
    elif path == "/api/v4/studio/compile":
        res = compile_visual_studio_v4(
            canvas=payload.get("canvas"),
            mission_title=str(payload.get("mission_title") or "Visual Prototype"),
            spec=payload.get("spec"),
        )
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/automations":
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
    elif path == "/api/v4/doctor/explain":
        res = explain_error_plain_language(str(payload.get("error") or payload.get("trace") or ""))
        handler._send_json(200, {"status": "ok", **res})
    elif path == "/api/v4/ide/handoff":
        res = ide_handoff_v4(
            ide=str(payload.get("ide") or "zed"),
            file_path=str(payload.get("file_path") or ""),
        )
        handler._send_json(200, {"status": "ok", **res})
    else:
        return False

    record_otel_span("praxis-command", f"POST {path}", (time.perf_counter() - t0) * 1000.0)
    return True
