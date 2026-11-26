"""PraXis OS v5.4.0 Feature, Security & Honesty Regression Suite."""
from __future__ import annotations

import http.client
import json
import socket
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

PRAXIS_ROOT = Path(__file__).resolve().parents[1]


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture()
def v54_server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Spin up an isolated localhost Command server for v5.4.0 API tests."""
    cfg_dir = tmp_path / "cfg"
    cache_dir = tmp_path / "cache"
    cfg_dir.mkdir()
    cache_dir.mkdir()
    (cache_dir / "workspaces").mkdir()
    monkeypatch.setenv("PRAXIS_CONFIG_DIR", str(cfg_dir))
    monkeypatch.setenv("PRAXIS_CACHE_DIR", str(cache_dir))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))

    import importlib

    from praxis_os import paths
    importlib.reload(paths)
    from praxis_os import db as db_mod
    importlib.reload(db_mod)
    from praxis_command import api_v4, auth, server
    importlib.reload(auth)
    importlib.reload(api_v4)
    importlib.reload(server)

    token = auth.get_or_create_session_token(cfg_dir)
    db_file = str(cache_dir / "praxis_os.db")
    db = db_mod.PraxisDB(path=db_file)
    _ = db.conn
    monkeypatch.setattr(api_v4, "PraxisDB", lambda *a, **kw: db_mod.PraxisDB(path=db_file))

    # Create a sample project workspace for file/diff/deploy tests
    proj_dir = cache_dir / "workspaces" / "proj_v54_demo"
    proj_dir.mkdir(parents=True, exist_ok=True)
    (proj_dir / "main.py").write_text("print('hello v5.4.0')\n", encoding="utf-8")
    db.upsert_factory_run({
        "id": "proj_v54_demo",
        "title": "Demo Project",
        "intent": "Demo",
        "workspace_path": str(proj_dir),
        "branch_name": "main",
        "stage": "verify",
        "status": "ready",
    })

    port = _pick_free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), server.PraXisHandler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        yield "127.0.0.1", port, token, cache_dir
    finally:
        httpd.shutdown()
        httpd.server_close()


def _req(
    host: str,
    port: int,
    method: str,
    path: str,
    body: bytes = b"",
    headers: dict[str, str] | None = None,
) -> tuple[int, bytes]:
    conn = http.client.HTTPConnection(host, port, timeout=5)
    hdrs = dict(headers or {})
    if body and "Content-Type" not in hdrs:
        hdrs["Content-Type"] = "application/json"
    conn.request(method, path, body=body, headers=hdrs)
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    return resp.status, data


def test_server_py_polish_invariants() -> None:
    srv = (PRAXIS_ROOT / "src/praxis_command/server.py").read_text(encoding="utf-8")
    assert "command_cockpit.html" not in srv
    assert "Z3-UNAVAILABLE" in srv
    # Verify no hardcoded Z3-SMT-MATHEMATICAL-SEAL-VERIFIED fallback in except block
    agui_idx = srv.find("def _send_ag_ui_stream")
    if agui_idx == -1:
        agui_idx = srv.find("/api/ag-ui/stream")
    agui_slice = srv[agui_idx : agui_idx + 1200]
    assert 'z3_cert = "Z3-SMT-MATHEMATICAL-SEAL-VERIFIED"' not in agui_slice
    # Verify /api/voice/commission has no unreachable hardcoded mission string
    assert "Build and verify autonomous software civilization module." not in srv


def test_project_files_diff_and_path_traversal_blocked(v54_server) -> None:
    host, port, token, _cache = v54_server
    hdrs = {"Authorization": f"Bearer {token}"}

    # Unauthenticated access must return 401
    st_unauth, _ = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/files")
    assert st_unauth == 401

    # Authenticated files list
    st_list, raw_list = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/files", headers=hdrs)
    assert st_list == 200
    assert "main.py" in json.loads(raw_list)["files"]

    # Path traversal blocked (HTTP 400/403)
    st_trav, _ = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/file?path=../../etc/passwd", headers=hdrs)
    assert st_trav in (400, 403)

    st_put_trav, _ = _req(
        host,
        port,
        "PUT",
        "/api/v4/projects/proj_v54_demo/file",
        json.dumps({"path": "../escape.txt", "content": "x"}).encode(),
        headers=hdrs,
    )
    assert st_put_trav in (400, 403)

    # Valid read + atomic write + diff
    st_read, raw_read = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/file?path=main.py", headers=hdrs)
    assert st_read == 200
    assert "v5.4.0" in json.loads(raw_read)["content"]

    st_put, _ = _req(
        host,
        port,
        "PUT",
        "/api/v4/projects/proj_v54_demo/file",
        json.dumps({"path": "main.py", "content": "print('updated')\n"}).encode(),
        headers=hdrs,
    )
    assert st_put == 200

    st_diff, _ = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/diff", headers=hdrs)
    assert st_diff == 200


def test_deploy_providers_and_dry_run_audit(v54_server) -> None:
    host, port, token, cache_dir = v54_server
    hdrs = {"Authorization": f"Bearer {token}"}

    st_prov, raw_prov = _req(host, port, "GET", "/api/v4/deploy/providers", headers=hdrs)
    assert st_prov == 200
    ids = {p["id"] for p in json.loads(raw_prov)["providers"]}
    assert {"cloudflare", "cloud_run", "kamal", "coolify", "github_pages"}.issubset(ids)

    # Unknown provider rejected with 400
    st_bad, _ = _req(
        host,
        port,
        "POST",
        "/api/v4/projects/proj_v54_demo/deploy",
        json.dumps({"provider": "unknown_cloud", "dry_run": True}).encode(),
        headers=hdrs,
    )
    assert st_bad == 400

    # Dry-run deploy succeeds & logs to deployments + portfolio_audit_log
    st_ok, raw_ok = _req(
        host,
        port,
        "POST",
        "/api/v4/projects/proj_v54_demo/deploy",
        json.dumps({"provider": "cloudflare", "dry_run": True}).encode(),
        headers=hdrs,
    )
    assert st_ok == 200
    dep_data = json.loads(raw_ok)
    assert dep_data["ok"] is True
    assert dep_data["deployment"]["status"] == "dry_run_ok"

    st_hist, raw_hist = _req(host, port, "GET", "/api/v4/projects/proj_v54_demo/deployments", headers=hdrs)
    assert st_hist == 200
    assert len(json.loads(raw_hist)["deployments"]) >= 1

    import sqlite3
    conn = sqlite3.connect(str(cache_dir / "praxis_os.db"))
    aud_cnt = conn.execute("SELECT COUNT(*) FROM portfolio_audit_log WHERE action='project_deploy'").fetchone()[0]
    conn.close()
    assert aud_cnt >= 1


def test_hardware_endpoints_headless_safe(v54_server) -> None:
    host, port, token, _cache = v54_server
    hdrs = {"Authorization": f"Bearer {token}"}

    st_tc, raw_tc = _req(host, port, "GET", "/api/v4/hardware/toolchains", headers=hdrs)
    assert st_tc == 200
    tcs = {t["id"] for t in json.loads(raw_tc)["toolchains"]}
    assert {"pio", "idf.py", "west", "cargo", "esptool.py", "openocd"}.issubset(tcs)

    st_ports, raw_ports = _req(host, port, "GET", "/api/v4/hardware/ports", headers=hdrs)
    assert st_ports == 200
    assert isinstance(json.loads(raw_ports)["ports"], list)

    st_build, raw_build = _req(
        host,
        port,
        "POST",
        "/api/v4/hardware/build",
        json.dumps({"toolchain": "cargo", "dry_run": True}).encode(),
        headers=hdrs,
    )
    assert st_build == 200
    assert json.loads(raw_build)["dry_run"] is True


def test_39_table_count_and_version_540() -> None:
    from praxis_os.readme_generator import collect_readme_metrics, generate_readme

    m = collect_readme_metrics(PRAXIS_ROOT)
    assert m["table_count"] == 39, f"Expected 39 tables, got {m['table_count']}"
    assert m["version"] == "5.4.0"

    mission = (PRAXIS_ROOT / "MISSION.yaml").read_text(encoding="utf-8")
    assert "39-table" in mission
    assert "5.4.0" in mission

    readme_preview = generate_readme(PRAXIS_ROOT, write_file=False)
    assert "5.4.0" in readme_preview
    assert "39-Table" in readme_preview
