#!/usr/bin/env python3
"""PraXis Aegis — 24/7 Autonomous Civilization Daemon
Manages continuous background telemetry, health monitoring, WAL compaction, and scheduled evolution.
Backed by the dual-sync SQLite WAL spine.
"""
from __future__ import annotations
import asyncio
import os
import sys
import time
from pathlib import Path

PRAXIS_HOME = Path(os.environ.get("PRAXIS_HOME", "/home/omrshrifmo/PraXis-OS"))
TELEMETRY_INTERVAL = 60       # seconds
EVOLUTION_HOUR = 4            # 04:00 wall clock

sys_path_src = PRAXIS_HOME / "src"
if str(sys_path_src) not in sys.path:
    sys.path.insert(0, str(sys_path_src))

from praxis_os.db import PraxisDB


def get_health(db: PraxisDB) -> dict:
    try:
        load = os.getloadavg()
    except Exception:
        load = (0.0, 0.0, 0.0)

    wal_file = Path(str(db.primary_path) + "-wal")
    wal_bytes = wal_file.stat().st_size if wal_file.exists() else 0

    return {
        "ts": int(time.time()),
        "load_1m": round(load[0], 2),
        "wal_bytes": wal_bytes,
        "wal_mb": round(wal_bytes / (1024 * 1024), 2),
        "pid": os.getpid(),
    }


async def trigger_evolution(db: PraxisDB):
    now_str = time.strftime("%Y-%m-%dT%H:%M:%S")
    print(f"[aegis] Evolution cycle triggered at {now_str}")
    db.log_telemetry("evolution_cycle_started", {"wall_clock": time.strftime("%H:%M")})
    # Run dual-sync checkpoint
    db.checkpoint_to_cache(force=True)
    db.log_telemetry("evolution_cycle_complete", {"status": "SUCCESS", "timestamp": time.time()})
    print("[aegis] Evolution cycle completed successfully.")


async def aegis_loop():
    db = PraxisDB()
    db.log_telemetry("aegis_started", {"pid": os.getpid()})
    print(f"[aegis] Daemon active. Primary={db.primary_path} Cache={db.cache_path} PID={os.getpid()}")

    last_evolution_day = -1
    tick = 0

    while True:
        await asyncio.sleep(TELEMETRY_INTERVAL)
        tick += 1

        health = get_health(db)
        db.log_telemetry("health_tick", health)

        # WAL compaction guard
        if health["wal_bytes"] > 50 * 1024 * 1024:  # > 50MB
            db.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            db.log_telemetry("wal_checkpoint", {"bytes_before": health["wal_bytes"]})
            print("[aegis] WAL checkpoint truncated.")

        # Dual-sync passive checkpoint
        db.checkpoint_to_cache(force=False)

        # Scheduled evolution
        now = time.localtime()
        if now.tm_hour == EVOLUTION_HOUR and now.tm_mday != last_evolution_day:
            last_evolution_day = now.tm_mday
            await trigger_evolution(db)


async def nightly_once():
    db = PraxisDB()
    await trigger_evolution(db)


if __name__ == "__main__":
    if "--nightly" in sys.argv:
        asyncio.run(nightly_once())
    else:
        try:
            asyncio.run(aegis_loop())
        except KeyboardInterrupt:
            print("[aegis] Daemon stopped.")
