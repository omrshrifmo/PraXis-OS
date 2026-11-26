"""Self-contained PraXis OS Sidecar Entrypoint for Tauri v2 Desktop (v5.1.1).

Runs the PraXis Command HTTP/WebSocket control plane (127.0.0.1:8420) together
with the real `praxis_aegis` daemon tick loop (scheduled automations, pending
missions, health telemetry, WAL checkpointing, rolling daily backups, and
glibc malloc_trim) in a single zero-terminal binary with clean SIGTERM/SIGINT exit.
"""

from __future__ import annotations

import ctypes
import os
import signal
import sys
import threading
from pathlib import Path
from typing import Any


def _ensure_src_on_path() -> None:
    if getattr(sys, "frozen", False):
        return
    root = Path(__file__).resolve().parent.parent.parent
    src = root / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))


def _trim_heap() -> None:
    try:
        libc = ctypes.CDLL("libc.so.6")
        libc.malloc_trim(0)
    except Exception:
        pass


def run_aegis_tick(db: Any = None) -> dict[str, Any]:
    """Execute one complete Aegis maintenance & automation tick."""
    from praxis_aegis.daemon import (
        get_health,
        process_pending_missions,
        process_scheduled_automations,
    )
    from praxis_os.backup_manager import maybe_run_daily_backup
    from praxis_os.db import PraxisDB

    store = db or PraxisDB()
    missions_done = process_pending_missions(store)
    automations_done = process_scheduled_automations(store)
    health = get_health(store)
    store.log_telemetry("sidecar_aegis_tick", health)
    if health.get("wal_bytes", 0) > 50 * 1024 * 1024:
        store.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    store.checkpoint_to_cache(force=False)
    backup_res = maybe_run_daily_backup()
    _trim_heap()
    return {
        "ok": True,
        "missions_processed": missions_done,
        "automations_processed": automations_done,
        "wal_bytes": health.get("wal_bytes", 0),
        "backup_created": bool(backup_res and backup_res.get("ok")),
    }


def _aegis_background_worker(stop_event: threading.Event, interval_s: float = 30.0) -> None:
    import traceback
    stop_event.wait(0.5)
    while not stop_event.is_set():
        try:
            run_aegis_tick()
        except Exception as exc:
            tb_summary = "".join(traceback.format_exception_only(type(exc), exc)).strip()
            try:
                from praxis_os.db import PraxisDB
                store = PraxisDB()
                store.log_telemetry_event("aegis_sidecar", "ERROR", 0.0, 0.0, tb_summary)
                store.post_blackboard("aegis-sidecar", f"ALERT [ERROR]: {tb_summary}", "alert")
            except Exception as inner_exc:
                sys.stderr.write(f"[praxis-sidecar] telemetry log failed: {inner_exc}\n")
        stop_event.wait(interval_s)


def main() -> None:
    _ensure_src_on_path()
    os.environ.setdefault("PRAXIS_HOST", "127.0.0.1")
    os.environ.setdefault("PRAXIS_PORT", "8420")

    stop_event = threading.Event()

    def _handle_signal(_signum: int, _frame: Any) -> None:
        stop_event.set()
        raise SystemExit(0)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _handle_signal)
        except Exception:
            pass

    t = threading.Thread(target=_aegis_background_worker, args=(stop_event,), daemon=True)
    t.start()

    from praxis_command.server import run_server

    try:
        run_server()
    finally:
        stop_event.set()


if __name__ == "__main__":
    main()
