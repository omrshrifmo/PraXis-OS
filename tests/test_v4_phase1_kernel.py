"""PraXis OS v4.0 — Phase 1 Backend Kernel, 12-Slot Hub & AG-UI WebSocket Tests."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import sys
import urllib.request
from pathlib import Path

PRAXIS_ROOT = Path(__file__).resolve().parents[1]
if str(PRAXIS_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))

from praxis_aegis.daemon import process_scheduled_automations  # noqa: E402
from praxis_aegis.telemetry import OTelRingBuffer  # noqa: E402
from praxis_command.ws_agui import encode_ws_frame, read_ws_frame  # noqa: E402
from praxis_forge.adapters.registry import UniversalToolRegistry, build_ide_handoff  # noqa: E402
from praxis_genesis.visual_compiler import compile_canvas_to_spec, compile_spec_to_canvas  # noqa: E402
from praxis_mind.graph_intel import (  # noqa: E402
    analyze_repo_graph,
    compute_blast_radius,
    compute_six_sigma,
    tarjan_scc,
)
from praxis_mind.or_scheduler import ORScheduler  # noqa: E402
from praxis_mind.router import BifrostRouter  # noqa: E402
from praxis_os.db import PraxisDB  # noqa: E402
from praxis_os.kernel_facade import (  # noqa: E402
    explain_error_plain_language,
    ship_mission_v4,
    start_mission_v4,
    undo_mission_v4,
)
from praxis_os.mcp_server import MCP_APP_RESOURCES, _render_mcp_app_resource  # noqa: E402
from praxis_silicon.hardware_studio import (  # noqa: E402
    analyze_firmware_budget,
    generate_isr_waveform,
    get_silicon_studio_snapshot,
    solve_pinout,
)


def test_or_scheduler_critical_path_and_drift() -> None:
    sched = ORScheduler().schedule_dag(max_workers=2)
    assert sched["makespan_min"] >= 10
    assert "spec_compile" in sched["critical_path"]
    assert "slsa_ship" in sched["critical_path"]
    assert len(sched["tasks"]) == 7

    rebalanced = ORScheduler().schedule_dag(max_workers=6)
    assert rebalanced["makespan_min"] <= sched["makespan_min"]


def test_graph_intel_tarjan_and_six_sigma(tmp_path: Path) -> None:
    cycles = tarjan_scc({"a": {"b"}, "b": {"c"}, "c": {"a"}, "d": set()})
    assert len(cycles) == 1 and set(cycles[0]) == {"a", "b", "c"}

    repo_graph = analyze_repo_graph(PRAXIS_ROOT)
    assert repo_graph["cycles"] == [], f"Circular deps found: {repo_graph['cycles']}"
    assert repo_graph["decoupling_score"] >= 94.0

    blast = compute_blast_radius("src/praxis_os/db.py", PRAXIS_ROOT, hops=2)
    assert "praxis_os" in blast["affected_packages"]

    sigma = compute_six_sigma(db_path=tmp_path / "sigma.db")
    assert sigma["cp"] > 1.0
    assert sigma["cpk"] > 1.0
    assert sigma["defect_ppm"] == 0.0


def test_bifrost_routing_p99_under_budget() -> None:
    router = BifrostRouter()
    bench = router.benchmark_routing(iterations=500)
    assert bench["within_budget"] is True
    assert bench["p99_ms"] <= 1.4, f"Bifrost p99={bench['p99_ms']}ms exceeded 1.4ms"
    tel = router.get_provider_telemetry()
    assert tel["free_pool_total"] >= 10


def test_universal_12_slot_adapter_registry(tmp_path: Path) -> None:
    db = PraxisDB(tmp_path / "slots.db")
    db.connect()
    reg = UniversalToolRegistry(db_path=db.primary_path)
    scan = reg.scan_slots(persist=True)
    assert scan["slot_count"] == 12
    assert scan["detected_adapters"] >= 5

    res = reg.set_slot_mode(slot_id=5, mode="pin", adapter_id="rust")
    assert res["ok"] is True
    assert res["slot"]["mode"] == "pin"
    assert res["slot"]["active_adapter_id"] == "rust"

    re_scan = reg.scan_slots(persist=False)
    slot5 = next(s for s in re_scan["slots"] if s["slot_id"] == 5)
    assert slot5["active_adapter_id"] == "rust"

    handoff = build_ide_handoff(PRAXIS_ROOT, ide="zed", file_path="README.md")
    assert handoff["deep_link"].startswith("zed://file/")
    db.close()


def test_silicon_hardware_studio() -> None:
    good = solve_pinout("esp32-s3")
    assert good["conflict_free"] is True

    bad = solve_pinout(
        "esp32-s3",
        peripherals=[
            {"name": "BUS_A", "bus": "SPI", "pins": {"MOSI": 11}},
            {"name": "BUS_B", "bus": "UART", "pins": {"TX": 11}},
        ],
    )
    assert bad["conflict_free"] is False
    assert any(c["type"] == "pin_collision" for c in bad["conflicts"])

    budget = analyze_firmware_budget("esp32-s3")
    assert budget["within_budget"] is True

    wf = generate_isr_waveform("esp32-s3", target_budget_us=50.0)
    assert wf["within_budget"] is True
    assert wf["p99_isr_us"] <= 14.2 < 50.0

    snap = get_silicon_studio_snapshot("riscv-rv64gcv")
    assert snap["active_mcu"] == "riscv-rv64gcv"


def test_aegis_otel_ring_and_automations(tmp_path: Path) -> None:
    ring = OTelRingBuffer(maxlen=16)
    for idx in range(24):
        ring.record_span("praxis-aegis", f"op_{idx}", float(idx))
    assert ring.stats()["count"] == 16

    db = PraxisDB(tmp_path / "auto.db")
    db.upsert_automation("auto_nightly", "Nightly Heal", "cron", "0 4 * * *", "kernel_db_heal")
    ran = process_scheduled_automations(db)
    assert ran == 1
    assert db.list_automations()[0]["run_count"] == 1
    db.close()


def test_genesis_visual_compiler_roundtrip(tmp_path: Path) -> None:
    canvas = {
        "nodes": [
            {"id": "n1", "label": "Start Gate Form", "kind": "screen"},
            {"id": "n2", "label": "Orders Table", "kind": "entity"},
        ],
        "edges": [{"source": "n1", "target": "n2"}],
    }
    compiled = compile_canvas_to_spec(canvas, mission_title="Orderix v4", target_dir=tmp_path)
    assert (tmp_path / "SPEC.md").exists()
    assert len(compiled["dag_tasks"]) == 2
    assert "Start Gate Form" in compiled["spec_md"]

    reverse = compile_spec_to_canvas(compiled)
    assert reverse["node_count"] >= 3


def test_v4_facade_lifecycle_and_mcp_apps(tmp_path: Path) -> None:
    db = PraxisDB(tmp_path / "facade.db")
    db.connect()
    started = start_mission_v4("Build Orderix Inventory App", db=db)
    assert started["mission_id"].startswith("msn_")
    assert started["z3_verified"] is True

    shipped = ship_mission_v4(started["mission_id"], db=db)
    assert shipped["shipped"] is True
    assert shipped["provenance_hash"].startswith("sha256:")

    undone = undo_mission_v4(started["mission_id"], db=db)
    assert undone["restored"] is True

    err = explain_error_plain_language("sqlite3.OperationalError: database is locked")
    assert err["fix_action"] == "wal_checkpoint"

    assert len(MCP_APP_RESOURCES) == 3
    html = _render_mcp_app_resource("ui://praxis/or-gantt")
    assert "CP-SAT Critical Path" in html
    db.close()


def test_live_server_v4_rest_and_agui_websocket() -> None:
    from praxis_command.auth import get_or_create_session_token
    tok = get_or_create_session_token()
    for ep in (
        "/api/v4/cockpit",
        "/api/v4/architecture/graph",
        "/api/v4/workflows/gantt",
        "/api/v4/tools/slots",
        "/api/v4/tools/peer-engines",
        "/api/v4/tools/bifrost",
        "/api/v4/silicon/studio",
        "/api/v4/knowledge?q=architecture",
        "/api/v4/automations",
        "/api/v4/telemetry/otel",
        "/api/v4/mcp/resources?uri=ui://praxis/diff-card",
    ):
        req = urllib.request.Request(
            f"http://127.0.0.1:8420{ep}",
            headers={"Authorization": f"Bearer {tok}"},
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data.get("status") == "ok"

    # Real RFC-6455 WebSocket handshake & ping-pong on /ws/ag-ui
    ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
    s = socket.create_connection(("127.0.0.1", 8420), timeout=4.0)
    try:
        req = (
            "GET /ws/ag-ui HTTP/1.1\r\n"
            "Host: 127.0.0.1:8420\r\n"
            f"Authorization: Bearer {tok}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        s.sendall(req.encode("ascii"))
        resp_head = b""
        while b"\r\n\r\n" not in resp_head:
            resp_head += s.recv(1024)
        expected_accept = base64.b64encode(
            hashlib.sha1((ws_key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
        ).decode("ascii")
        assert b"101 Switching Protocols" in resp_head
        assert expected_accept.encode("ascii") in resp_head

        # Initial telemetry:pulse frame
        op, initial = read_ws_frame(s)  # type: ignore[misc]
        assert op == 0x1
        pulse_evt = json.loads(initial.decode("utf-8"))
        assert pulse_evt["type"] == "telemetry:pulse"

        # Send masked client event and read ACK
        payload_bytes = json.dumps({"type": "shell:zoom_changed", "payload": {"level": "L1"}}).encode("utf-8")
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload_bytes))
        header = bytearray([0x81, 0x80 | len(payload_bytes)]) + mask + masked
        s.sendall(bytes(header))

        op2, ack_bytes = read_ws_frame(s)  # type: ignore[misc]
        assert op2 == 0x1
        ack_evt = json.loads(ack_bytes.decode("utf-8"))
        assert ack_evt["type"] == "shell:zoom_changed:ack"

        # Clean close
        s.sendall(encode_ws_frame(b"", opcode=0x8))
    finally:
        s.close()
