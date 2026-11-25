"""Self-contained PraXis OS Sidecar Entrypoint for Tauri v2 Desktop (v5.1.0).

Runs the PraXis Command HTTP/WebSocket control plane (127.0.0.1:8420) together
with the rolling daily SQLite WAL backup check in a single zero-terminal binary.
"""

from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path


def _ensure_src_on_path() -> None:
    if getattr(sys, "frozen", False):
        return
    root = Path(__file__).resolve().parent.parent.parent
    src = root / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))


def _aegis_background_worker() -> None:
    from praxis_os.backup_manager import maybe_run_daily_backup

    while True:
        try:
            maybe_run_daily_backup()
        except Exception:
            pass
        time.sleep(3600)


def main() -> None:
    _ensure_src_on_path()
    os.environ.setdefault("PRAXIS_HOST", "127.0.0.1")
    os.environ.setdefault("PRAXIS_PORT", "8420")

    t = threading.Thread(target=_aegis_background_worker, daemon=True)
    t.start()

    from praxis_command.server import run_server

    host = os.environ.get("PRAXIS_HOST", "127.0.0.1")
    port = int(os.environ.get("PRAXIS_PORT", "8420"))
    run_server(host=host, port=port)


if __name__ == "__main__":
    main()
