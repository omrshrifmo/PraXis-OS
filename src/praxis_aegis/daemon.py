#!/usr/bin/env python3
"""PraXis Aegis — 24/7 Autonomous Civilization Daemon"""
import asyncio
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

PRAXIS_HOME = Path(os.environ.get("PRAXIS_HOME", "/home/omrshrifmo/PraXis-OS"))
DB_PATH = Path("/cache/praxis/praxis_os.db")
TELEMETRY_INTERVAL = 60       # seconds
EVOLUTION_HOUR = 4            # 04:00 wall clock
EVOLUTION_INTERVAL = 3600     # check every hour

# ── DB helpers ─────────────────────────────────────────────────────────────────

def ensure_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts INTEGER NOT NULL,
            event TEXT NOT NULL,
            payload TEXT
        )
    """)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.commit()
    return conn

def write_event(conn, event: str, payload: dict = None):
    try:
        conn.execute(
            "INSERT INTO telemetry_events (event_type, payload_json, created_at) VALUES (?, ?, ?)",
            (event, json.dumps(payload or {}), time.time())
        )
        conn.commit()
    except Exception:
        pass

def wal_size_bytes(db_path: Path) -> int:
    wal = Path(str(db_path) + "-wal")
    return wal.stat().st_size if wal.exists() else 0

# ── Health check ───────────────────────────────────────────────────────────────

def run_health_check() -> dict:
    try:
        load = os.getloadavg()
    except AttributeError:
        load = [0, 0, 0]
    wal = wal_size_bytes(DB_PATH)
    return {
        "ts": int(time.time()),
        "load_1m": round(load[0], 2),
        "wal_bytes": wal,
        "wal_mb": round(wal / 1024 / 1024, 2),
        "pid": os.getpid(),
    }

# ── Nightly evolution stub ─────────────────────────────────────────────────────

async def trigger_nightly_evolution(conn):
    print(f"[aegis] Nightly evolution triggered at {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    write_event(conn, "nightly_evolution_started", {"wall_clock": time.strftime("%H:%M")})
    # Stub: in production, invoke kernel_evolve, kernel_sync_vault, etc.
    await asyncio.sleep(1)
    write_event(conn, "nightly_evolution_complete", {"duration_s": 1})
    print("[aegis] Nightly evolution complete (stub)")

# ── Main loop ──────────────────────────────────────────────────────────────────

async def aegis_loop():
    conn = ensure_db()
    write_event(conn, "aegis_started", {"pid": os.getpid()})
    print(f"[aegis] Started. DB={DB_PATH} PID={os.getpid()}")

    last_evolution_day = -1
    tick = 0

    while True:
        await asyncio.sleep(TELEMETRY_INTERVAL)
        tick += 1

        # Health telemetry
        health = run_health_check()
        write_event(conn, "health_tick", health)
        print(f"[aegis] tick={tick} load={health['load_1m']} wal={health['wal_mb']}MB")

        # WAL compaction guard
        if health["wal_bytes"] > 50 * 1024 * 1024:  # > 50MB
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            write_event(conn, "wal_checkpoint", {"bytes_before": health["wal_bytes"]})
            print("[aegis] WAL checkpoint triggered")

        # Nightly evolution
        now = time.localtime()
        if now.tm_hour == EVOLUTION_HOUR and now.tm_mday != last_evolution_day:
            last_evolution_day = now.tm_mday
            await trigger_nightly_evolution(conn)

async def nightly_once():
    conn = ensure_db()
    await trigger_nightly_evolution(conn)

# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if "--nightly" in sys.argv:
        asyncio.run(nightly_once())
    else:
        try:
            asyncio.run(aegis_loop())
        except KeyboardInterrupt:
            print("[aegis] Stopped by user")
