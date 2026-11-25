"""Subprocess integration test for sidecar_main.py (server + real Aegis loop + SIGTERM + <=64 MiB)."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _read_rss_mb(pid: int) -> float:
    status_file = Path(f"/proc/{pid}/status")
    if not status_file.exists():
        return 0.0
    for line in status_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("VmRSS:"):
            kb = int(line.split()[1])
            return round(kb / 1024.0, 2)
    return 0.0


def test_sidecar_subprocess_aegis_loop_ram_and_sigterm(tmp_path: Path):
    port = _free_port()
    ssl_port = _free_port()
    db_path = tmp_path / "sidecar_sub.db"
    backups_dir = tmp_path / "backups"
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO_ROOT / "src"),
        "PRAXIS_HOST": "127.0.0.1",
        "PRAXIS_PORT": str(port),
        "PRAXIS_SSL_PORT": str(ssl_port),
        "PRAXIS_DB_PATH": str(db_path),
        "PRAXIS_BACKUPS_DIR": str(backups_dir),
    }

    proc = subprocess.Popen(
        [sys.executable, str(REPO_ROOT / "src" / "praxis_command" / "sidecar_main.py")],
        cwd=str(REPO_ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        health_ok = False
        for _ in range(30):
            if proc.poll() is not None:
                break
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=0.5) as resp:
                    if resp.status == 200:
                        health_ok = True
                        break
            except Exception:
                time.sleep(0.15)
        assert health_ok is True

        # Wait briefly for first Aegis background tick (creates rolling backup in PRAXIS_BACKUPS_DIR)
        tick_recorded = False
        for _ in range(25):
            if backups_dir.exists() and any(backups_dir.glob("praxis_os_*.db")):
                tick_recorded = True
                break
            time.sleep(0.2)
        assert tick_recorded is True

        rss_mb = _read_rss_mb(proc.pid)
        assert rss_mb <= 64.0, f"Sidecar RSS {rss_mb} MiB exceeded 64 MiB limit"
    finally:
        proc.terminate()
        rc = proc.wait(timeout=5.0)
        assert rc in (0, -15)
