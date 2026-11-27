"""PraXis OS v5.3.0 Hardening, Security, Versioning, and Anti-Slop Regression Suite."""
from __future__ import annotations

import base64
import http.client
import json
import re
import socket
import threading
import time
from pathlib import Path

import pytest

from praxis_command import auth
from praxis_command.server import PraXisHandler, ReusableThreadingServer, resolve_bind_host
from praxis_forge.adapters.registry import UniversalToolRegistry
from praxis_forge.factory_runner import FactoryRunner
from praxis_os._version import __version__ as VERSION
from praxis_os.db import PraxisDB
from praxis_sentinel.gates import ProofOfDone

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def live_server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PRAXIS_CONFIG_DIR", str(cfg_dir))
    monkeypatch.delenv("PRAXIS_SESSION_TOKEN", raising=False)
    auth._SESSION_TOKEN_CACHE = None
    auth.reset_rate_limiter_for_tests()
    token = auth.get_or_create_session_token(force_reload=True)

    srv = ReusableThreadingServer(("127.0.0.1", 0), PraXisHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield "127.0.0.1", port, token, cfg_dir
    finally:
        srv.shutdown()
        srv.server_close()


def _http_req(
    host: str,
    port: int,
    method: str,
    path: str,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    conn = http.client.HTTPConnection(host, port, timeout=5)
    hdrs = dict(headers or {})
    if body is not None and "Content-Type" not in hdrs:
        hdrs["Content-Type"] = "application/json"
    conn.request(method, path, body=body, headers=hdrs)
    resp = conn.getresponse()
    data = resp.read()
    resp_hdrs = {k.lower(): v for k, v in resp.getheaders()}
    conn.close()
    return resp.status, resp_hdrs, data


def test_unauthenticated_write_routes_return_401(live_server):
    host, port, _token, _cfg = live_server
    for path in ("/api/v4/code/execute", "/api/mcp/call", "/api/sql", "/api/auth/session"):
        status, _, _ = _http_req(host, port, "POST", path, b"{}")
        assert status == 401, f"Expected 401 for unauthenticated POST {path}, got {status}"

    # Unauthenticated WebSocket upgrade must return 401
    ws_key = base64.b64encode(b"the sample nonce").decode("ascii")
    s = socket.create_connection((host, port), timeout=3)
    s.sendall(
        (
            "GET /ws/ag-ui HTTP/1.1\r\n"
            "Host: 127.0.0.1\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
    )
    raw = s.recv(1024).decode("utf-8", errors="ignore")
    s.close()
    assert "401" in raw


def test_authenticated_session_and_token_file(live_server):
    host, port, token, cfg_dir = live_server
    tok_file = cfg_dir / "session.token"
    assert tok_file.exists()
    assert tok_file.read_text(encoding="utf-8").strip() == token
    assert (tok_file.stat().st_mode & 0o777) == 0o600

    status, hdrs, _ = _http_req(
        host,
        port,
        "POST",
        "/api/auth/session",
        b"{}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert status == 200
    assert "HttpOnly" in hdrs.get("set-cookie", "")
    assert "SameSite=Strict" in hdrs.get("set-cookie", "")

    sql_status, _, sql_body = _http_req(
        host,
        port,
        "POST",
        "/api/sql",
        json.dumps({"query": "SELECT 1 AS ok"}).encode(),
        headers={"Authorization": f"Bearer {token}"},
    )
    assert sql_status == 200
    assert json.loads(sql_body)["rows"] == [[1]]


def test_default_localhost_and_lan_guard(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("PRAXIS_HOST", raising=False)
    monkeypatch.delenv("PRAXIS_ALLOW_LAN", raising=False)
    assert resolve_bind_host() == "127.0.0.1"
    assert resolve_bind_host("0.0.0.0") == "127.0.0.1"


def test_oversized_body_returns_413(live_server):
    host, port, token, _ = live_server
    conn = http.client.HTTPConnection(host, port, timeout=5)
    conn.putrequest("POST", "/api/sql")
    conn.putheader("Authorization", f"Bearer {token}")
    conn.putheader("Content-Type", "application/json")
    conn.putheader("Content-Length", str(11 * 1024 * 1024))
    conn.endheaders()
    resp = conn.getresponse()
    conn.close()
    assert resp.status == 413


def test_bad_git_refs_and_pragma_rejected(live_server):
    host, port, token, _ = live_server
    hdrs = {"Authorization": f"Bearer {token}"}

    for bad_ref in ("--help", "../etc/passwd", "HEAD;rm -rf"):
        st, _, _ = _http_req(
            host, port, "POST", "/api/rollback", json.dumps({"ref": bad_ref}).encode(), headers=hdrs
        )
        assert st == 400

    st_pragma, _, _ = _http_req(
        host,
        port,
        "POST",
        "/api/sql",
        json.dumps({"query": "PRAGMA table_info(missions)"}).encode(),
        headers=hdrs,
    )
    assert st_pragma == 400


def test_pair_verify_lockout_429(live_server):
    host, port, _token, _ = live_server
    for _ in range(5):
        st, _, _ = _http_req(host, port, "POST", "/api/pair/verify", json.dumps({"pin": "000000"}).encode())
        assert st == 400
    st_locked, _, _ = _http_req(host, port, "POST", "/api/pair/verify", json.dumps({"pin": "000000"}).encode())
    assert st_locked == 429


def test_zero_hardcoded_user_or_cache_paths():
    pattern = re.compile(r"(/home/omrshrifmo|/cache/praxis)")
    for sub in ("src", "config", "scripts", "src-tauri/src"):
        base = REPO_ROOT / sub
        if not base.exists():
            continue
        for f in base.rglob("*"):
            if f.is_file() and f.suffix not in (".pyc", ".png", ".ico", ".svg"):
                txt = f.read_text(encoding="utf-8", errors="ignore")
                assert not pattern.search(txt), f"Hardcoded path found in {f}"


def test_router_no_document_title_hack():
    router_txt = (REPO_ROOT / "src" / "praxis_mind" / "router.py").read_text(encoding="utf-8")
    assert "document.title" not in router_txt


def test_gates_honesty_and_proprietary_license(tmp_path: Path):
    runner = ProofOfDone()
    # Gate 11 checks LICENSE for Proprietary
    passed11, _, _, ev11 = runner._gate_11_legal(REPO_ROOT)
    assert passed11 and ev11["proprietary_license"] is True

    # Gate 9 checks README.md for version and Proprietary
    passed9, _, _, ev9 = runner._gate_9_release(REPO_ROOT)
    assert ev9["readme_ok"] is True

    # Gate 3 fails if ruff reports a violation
    bad_src = tmp_path / "src"
    bad_src.mkdir(parents=True)
    (bad_src / "bad.py").write_text("import os\nx = undefined_var\n", encoding="utf-8")
    passed3, _, detail3, ev3 = runner._gate_3_code_quality(tmp_path)
    assert passed3 is False
    assert ev3["ruff_returncode"] != 0
    assert "clean" not in detail3


def test_clarifying_questions_lifecycle(live_server):
    host, port, token, _ = live_server
    hdrs = {"Authorization": f"Bearer {token}"}
    st, _, body = _http_req(
        host, port, "POST", "/api/v4/questions", json.dumps({"question": "Target port?"}).encode(), headers=hdrs
    )
    assert st == 201
    qid = json.loads(body)["question"]["id"]

    st_g, _, body_g = _http_req(host, port, "GET", "/api/v4/questions", headers=hdrs)
    assert st_g == 200
    assert any(q["id"] == qid for q in json.loads(body_g)["questions"])

    st_a, _, body_a = _http_req(
        host, port, "POST", f"/api/v4/questions/{qid}/answer", json.dumps({"answer": "8420"}).encode(), headers=hdrs
    )
    assert st_a == 200
    assert json.loads(body_a)["question"]["status"] == "answered"


def test_frontend_views_i18n_and_dual_browser_adapters():
    app_txt = (REPO_ROOT / "frontend" / "src" / "App.tsx").read_text(encoding="utf-8")
    lazy_views = re.findall(r"const\s+\w+\s*=\s*lazy\(", app_txt)
    assert len(lazy_views) >= 23
    assert "MyProductsHomeView" in app_txt

    en = json.loads((REPO_ROOT / "frontend" / "src" / "locales" / "en.json").read_text(encoding="utf-8"))
    ar = json.loads((REPO_ROOT / "frontend" / "src" / "locales" / "ar-EG.json").read_text(encoding="utf-8"))
    assert set(en.keys()) == set(ar.keys())

    reg = UniversalToolRegistry()
    assert reg.get("headless-browser") is not None
    assert reg.get("human-takeover-browser") is not None


def test_narrative_fields_and_no_slop_stubs(tmp_path: Path):
    db = PraxisDB(tmp_path / "test.db")
    run_id = f"run_{int(time.time())}"
    db.upsert_factory_run({"id": run_id, "title": "TestApp", "intent": "Test", "stage": "build", "status": "building"})
    detail = FactoryRunner(db).get_run_detail(run_id)
    assert detail is not None
    assert {"completed", "in_progress", "up_next"}.issubset(detail.keys())

    srv_txt = (REPO_ROOT / "src" / "praxis_command" / "server.py").read_text(encoding="utf-8")
    assert "NotImplementedError" not in srv_txt
    assert "TODO" not in srv_txt
    assert VERSION == "5.4.2"
