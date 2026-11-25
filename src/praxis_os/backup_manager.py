"""Online Rolling SQLite WAL Backup & Restore Manager (PraXis OS v5.1).

Uses Python's online `sqlite3.Connection.backup()` API (safe while WAL is active)
to write atomic timestamped snapshots to `~/.local/share/praxis-os/backups/`,
retaining the last 7 rolling backups.
"""

from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from typing import Any

from praxis_os.db import PRIMARY_DB, PraxisDB

DEFAULT_RETENTION = 7


def get_backups_dir() -> Path:
    custom = os.environ.get("PRAXIS_BACKUPS_DIR", "").strip()
    base = Path(custom) if custom else Path.home() / ".local" / "share" / "praxis-os" / "backups"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _prune_old_backups(backups_dir: Path, keep: int = DEFAULT_RETENTION) -> int:
    files = sorted(backups_dir.glob("praxis_os_*.db"), key=lambda p: p.stat().st_mtime, reverse=True)
    removed = 0
    for old in files[keep:]:
        try:
            old.unlink()
            removed += 1
        except OSError:
            pass
    return removed


def create_backup(db_path: Path | None = None, keep: int = DEFAULT_RETENTION, prefix: str = "praxis_os") -> dict[str, Any]:
    """Create an online SQLite backup using sqlite3.Connection.backup()."""
    src_path = Path(db_path) if db_path else Path(os.environ.get("PRAXIS_DB_PATH") or PRIMARY_DB)
    if not src_path.exists():
        # Initialize empty DB cleanly if not yet created
        PraxisDB(src_path)

    backups_dir = get_backups_dir()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    ms = int((time.time() % 1) * 1000)
    filename = f"{prefix}_{stamp}_{ms:03d}.db"
    tmp_dest = backups_dir / f".{filename}.tmp"
    final_dest = backups_dir / filename

    src_conn = sqlite3.connect(str(src_path), timeout=5.0)
    dst_conn = sqlite3.connect(str(tmp_dest), timeout=5.0)
    try:
        src_conn.backup(dst_conn)
        dst_conn.commit()
    finally:
        dst_conn.close()
        src_conn.close()

    tmp_dest.replace(final_dest)
    pruned = _prune_old_backups(backups_dir, keep=keep)
    st = final_dest.stat()
    return {
        "ok": True,
        "name": final_dest.name,
        "path": str(final_dest),
        "size_bytes": st.st_size,
        "created_at": st.st_mtime,
        "pruned": pruned,
    }


def list_backups() -> dict[str, Any]:
    """List available rolling SQLite backups newest-first."""
    backups_dir = get_backups_dir()
    items: list[dict[str, Any]] = []
    for p in sorted(backups_dir.glob("*.db"), key=lambda x: x.stat().st_mtime, reverse=True):
        st = p.stat()
        items.append(
            {
                "name": p.name,
                "size_bytes": st.st_size,
                "size_kb": round(st.st_size / 1024.0, 1),
                "created_at": st.st_mtime,
            }
        )
    return {"ok": True, "backups_dir": str(backups_dir), "backups": items, "count": len(items)}


def get_backup_file_path(name: str) -> Path | None:
    """Safely resolve a backup filename strictly inside the backups directory."""
    clean = Path(name).name
    if not clean or clean != name or not clean.endswith(".db"):
        return None
    target = (get_backups_dir() / clean).resolve()
    root = get_backups_dir().resolve()
    if root not in target.parents or not target.exists():
        return None
    return target


def restore_backup(name: str, db_path: Path | None = None) -> dict[str, Any]:
    """Verify PRAGMA integrity_check == ok, snapshot current DB, and restore cleanly."""
    backup_file = get_backup_file_path(name)
    if not backup_file:
        return {"ok": False, "error": f"Backup not found: {name}"}

    chk_conn = sqlite3.connect(str(backup_file), timeout=5.0)
    try:
        row = chk_conn.execute("PRAGMA integrity_check").fetchone()
        integrity = str(row[0]).lower() if row else "error"
    finally:
        chk_conn.close()

    if integrity != "ok":
        return {"ok": False, "error": f"Backup integrity check failed: {integrity}"}

    target_db = Path(db_path) if db_path else Path(os.environ.get("PRAXIS_DB_PATH") or PRIMARY_DB)
    safety = create_backup(db_path=target_db, keep=10, prefix="pre_restore") if target_db.exists() else None

    src_conn = sqlite3.connect(str(backup_file), timeout=5.0)
    dst_conn = sqlite3.connect(str(target_db), timeout=5.0)
    try:
        src_conn.backup(dst_conn)
        dst_conn.commit()
    finally:
        dst_conn.close()
        src_conn.close()

    return {
        "ok": True,
        "restored_from": backup_file.name,
        "integrity_check": "ok",
        "pre_restore_snapshot": safety["name"] if safety else "",
    }


def maybe_run_daily_backup(db_path: Path | None = None) -> dict[str, Any] | None:
    """Create a rolling backup if the latest backup is older than 24 hours."""
    backups = list_backups()["backups"]
    if backups and (time.time() - float(backups[0]["created_at"])) < 86400.0:
        return None
    return create_backup(db_path=db_path)
