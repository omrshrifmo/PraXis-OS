"""PraXis OS — Core Database Layer (Dual-Sync SQLite WAL Spine).
Maintains primary persistence in ~/.gemini/config/memory/praxis_os.db with
automatic dual-sync checkpointing to /cache/praxis/praxis_os.db.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import time
from pathlib import Path
from typing import Any

PRIMARY_DB = Path.home() / ".gemini/config/memory/praxis_os.db"
CACHE_DB = Path("/cache/praxis/praxis_os.db")
LEGACY_KERNEL_DB = Path.home() / ".gemini/config/memory/autonomy_kernel.db"
LEGACY_CACHE_DB = Path.home() / ".gemini/config/memory/semantic_cache.db"

# Core DDL defining all 16 canonical WAL tables and FTS5 search virtual tables
DDL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS missions (
    id TEXT PRIMARY KEY,
    objective TEXT,
    autonomy_level INTEGER DEFAULT 4,
    priority_score REAL,
    decision_policy TEXT,
    status TEXT DEFAULT 'ACTIVE',
    yaml_path TEXT,
    created_at REAL,
    updated_at REAL,
    rollback_ref TEXT
);

CREATE TABLE IF NOT EXISTS memory_records (
    id TEXT PRIMARY KEY,
    layer TEXT,
    event_type TEXT,
    mission_id TEXT,
    summary TEXT,
    root_cause TEXT,
    fix_or_pattern TEXT,
    counterfactual_rejected TEXT,
    falsifiable_condition TEXT,
    evidence_id TEXT,
    confidence REAL DEFAULT 1.0,
    reusable INTEGER DEFAULT 1,
    ttl_expires_at REAL,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS world_model_edges (
    source_node TEXT,
    relation TEXT,
    target_node TEXT,
    repo_path TEXT,
    weight REAL DEFAULT 1.0,
    updated_at REAL,
    PRIMARY KEY (source_node, relation, target_node)
);

CREATE TABLE IF NOT EXISTS evidence_store (
    id TEXT PRIMARY KEY,
    mission_id TEXT,
    repo_path TEXT,
    gates_json TEXT,
    status TEXT DEFAULT 'PASSED',
    confidence_score REAL DEFAULT 0.98,
    rollback_ref TEXT,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS evaluation_metrics (
    metric_name TEXT PRIMARY KEY,
    value REAL,
    runs INTEGER DEFAULT 1,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS blackboard (
    workstream TEXT PRIMARY KEY,
    status TEXT,
    owner_agent TEXT,
    blocker TEXT,
    requested_input TEXT,
    evidence_links TEXT,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS strategies (
    id TEXT PRIMARY KEY,
    domain TEXT,
    variant_id TEXT,
    steps_json TEXT,
    runs INTEGER DEFAULT 1,
    avg_value_score REAL DEFAULT 0.0,
    promoted INTEGER DEFAULT 0,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS benchmarks (
    id TEXT PRIMARY KEY,
    suite_name TEXT,
    score REAL,
    details_json TEXT,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS budget_ledger (
    entry_key TEXT PRIMARY KEY,
    value REAL,
    description TEXT,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS file_ownership_locks (
    file_path TEXT PRIMARY KEY,
    owner_agent TEXT,
    mission_id TEXT,
    worktree_path TEXT,
    locked_at TEXT
);

CREATE TABLE IF NOT EXISTS sop_library (
    sop_id TEXT PRIMARY KEY,
    category TEXT,
    title TEXT,
    trigger_keywords TEXT,
    steps_json TEXT,
    verification_gate TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS cowork_sessions (
    session_id TEXT PRIMARY KEY,
    title TEXT,
    mode TEXT,
    active_artifacts_json TEXT,
    annotations_json TEXT,
    shared_state_json TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS dag_workflows (
    id TEXT PRIMARY KEY,
    mission_id TEXT,
    stages_json TEXT,
    status TEXT DEFAULT 'PENDING',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS knowledge_base_docs (
    id TEXT PRIMARY KEY,
    title TEXT,
    source TEXT,
    category TEXT,
    content TEXT,
    tags TEXT,
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS prompt_templates (
    template_id TEXT PRIMARY KEY,
    preset TEXT,
    target_agent TEXT,
    system_frame TEXT,
    verification_checklist TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS telemetry_events (
    event_id TEXT PRIMARY KEY,
    subsystem TEXT,
    latency_ms REAL,
    ram_mb REAL,
    status TEXT,
    recorded_at TEXT,
    event_type TEXT,
    payload_json TEXT DEFAULT '{}',
    duration_ms REAL DEFAULT 0.0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE VIRTUAL TABLE IF NOT EXISTS vault_skills_fts USING fts5(
    name,
    description,
    path UNINDEXED,
    keywords
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_knowledge USING fts5(
    title, content, tags, content='knowledge_base_docs', content_rowid='rowid'
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_memory USING fts5(
    summary, root_cause, fix_or_pattern, content='memory_records', content_rowid='rowid'
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_sop USING fts5(
    title, trigger_keywords, steps_json, content='sop_library', content_rowid='rowid'
);
"""


class PraxisDB:
    def __init__(self, path: str | Path | None = None):
        if path:
            self.primary_path = Path(path)
        else:
            self.primary_path = PRIMARY_DB

        self.cache_path = CACHE_DB
        self.primary_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection | None = None
        self._last_sync_time: float = 0.0

    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            # If primary does not exist but cache does, copy cache to primary
            if not self.primary_path.exists() and self.cache_path.exists():
                shutil.copy2(self.cache_path, self.primary_path)

            self._conn = sqlite3.connect(str(self.primary_path), check_same_thread=False, timeout=30.0)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.execute("PRAGMA busy_timeout=30000;")
            self._conn.executescript(DDL)
            self._conn.commit()

        return self._conn

    @property
    def db_path(self) -> Path:
        return self.primary_path

    @property
    def conn(self) -> sqlite3.Connection:
        return self.connect()

    def __enter__(self) -> sqlite3.Connection:
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

    def checkpoint_wal(self) -> bool:
        """Run WAL checkpoint on primary database and dual-sync."""
        try:
            self.conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
            return self.checkpoint_to_cache(force=True)
        except Exception:
            return False

    def checkpoint_to_cache(self, force: bool = False) -> bool:
        """Dual-sync: Backup primary DB to cache storage."""
        now = time.time()
        if not force and (now - self._last_sync_time) < 15:
            return False

        try:
            # Checkpoint primary WAL
            self.conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
            # Snapshot backup
            dst = sqlite3.connect(str(self.cache_path))
            with dst:
                self.conn.backup(dst)
            dst.close()
            self._last_sync_time = now
            return True
        except Exception:
            return False

    def list_tables(self) -> list[str]:
        cur = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "AND name NOT LIKE '%_data' AND name NOT LIKE '%_idx' AND name NOT LIKE '%_content' "
            "AND name NOT LIKE '%_docsize' AND name NOT LIKE '%_config'"
        )
        return [row[0] for row in cur.fetchall()]

    def migrate_from_legacy(self) -> dict[str, Any]:
        """Trigger migration from legacy autonomy_kernel.db and semantic_cache.db into praxis_os.db."""
        from praxis_os.migrate_legacy import migrate_all
        return migrate_all()

    def get_table_counts(self) -> dict[str, int]:
        counts = {}
        for t in self.list_tables():
            try:
                cnt = self.conn.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
                counts[t] = cnt
            except Exception:
                counts[t] = 0
        return counts

    def blackboard_write(self, key: str, value: str, agent_id: str = "system") -> None:
        now = time.time()
        self.conn.execute(
            """INSERT INTO blackboard (workstream, status, owner_agent, blocker, requested_input, evidence_links, updated_at)
               VALUES (?, ?, ?, '', '', '', ?)
               ON CONFLICT(workstream) DO UPDATE SET
               status=excluded.status, owner_agent=excluded.owner_agent, updated_at=excluded.updated_at""",
            (key, value, agent_id, now)
        )
        self.conn.commit()
        self.checkpoint_to_cache()

    def blackboard_read(self, key: str) -> str | None:
        cur = self.conn.execute("SELECT status FROM blackboard WHERE workstream=?", (key,))
        row = cur.fetchone()
        return row[0] if row else None

    def get_preferences(self) -> dict[str, Any]:
        """Fetch user preferences from blackboard or return defaults."""
        defaults = {
            "language": "en",
            "theme": "light",
            "ui_mode": "focus",
            "autonomy_level": "balanced",
            "onboarding_completed": False,
        }
        val = self.blackboard_read("user_preferences")
        if not val:
            return defaults
        try:
            stored = json.loads(val)
            if isinstance(stored, dict):
                defaults.update(stored)
        except Exception:
            pass
        return defaults

    def set_preferences(self, updates: dict[str, Any]) -> dict[str, Any]:
        """Update and persist user preferences into blackboard."""
        current = self.get_preferences()
        current.update(updates)
        self.blackboard_write("user_preferences", json.dumps(current), agent_id="praxis_command")
        return current

    def get_paired_devices(self) -> list[dict[str, Any]]:
        """Fetch list of verified paired mobile devices."""
        val = self.blackboard_read("paired_devices")
        if not val:
            return []
        try:
            devices = json.loads(val)
            return devices if isinstance(devices, list) else []
        except Exception:
            return []

    def add_paired_device(self, device_info: dict[str, Any]) -> list[dict[str, Any]]:
        """Add a paired device record."""
        devices = self.get_paired_devices()
        devices.append(device_info)
        self.blackboard_write("paired_devices", json.dumps(devices), agent_id="praxis_command")
        return devices

    def search_skills(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """<1ms FTS5 search across all 4,376+ skills, SOPs, and domain packs."""
        results = []
        try:
            # Clean search query for FTS5 syntax
            clean_q = "".join([c if c.isalnum() or c in " _-" else " " for c in query]).strip()
            if not clean_q:
                clean_q = query

            terms = clean_q.split()
            fts_match = " OR ".join([f'"{t}"*' for t in terms if t])
            if not fts_match:
                fts_match = f'"{clean_q}"'

            cur = self.conn.execute(
                "SELECT name, description, path, keywords FROM vault_skills_fts "
                "WHERE vault_skills_fts MATCH ? LIMIT ?",
                (fts_match, limit),
            )
            for row in cur.fetchall():
                results.append({
                    "name": row["name"],
                    "description": row["description"],
                    "path": row["path"],
                    "keywords": row["keywords"],
                    "source": "vault_skills_fts",
                })
        except Exception:
            # Fallback to LIKE
            cur = self.conn.execute(
                "SELECT name, description, path, keywords FROM vault_skills_fts "
                "WHERE name LIKE ? OR description LIKE ? LIMIT ?",
                (f"%{query}%", f"%{query}%", limit),
            )
            for row in cur.fetchall():
                results.append({
                    "name": row["name"],
                    "description": row["description"],
                    "path": row["path"],
                    "keywords": row["keywords"],
                    "source": "vault_skills_fts_like",
                })

        return results

    def search_memory(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search across memory_records using FTS5 or LIKE."""
        results = []
        try:
            cur = self.conn.execute(
                "SELECT id, summary, root_cause, fix_or_pattern, confidence FROM memory_records "
                "WHERE rowid IN (SELECT rowid FROM fts_memory WHERE fts_memory MATCH ?) LIMIT ?",
                (query, limit),
            )
            for row in cur.fetchall():
                results.append(dict(row))
        except Exception:
            cur = self.conn.execute(
                "SELECT id, summary, root_cause, fix_or_pattern, confidence FROM memory_records "
                "WHERE summary LIKE ? OR fix_or_pattern LIKE ? LIMIT ?",
                (f"%{query}%", f"%{query}%", limit),
            )
            for row in cur.fetchall():
                results.append(dict(row))
        return results

    def log_telemetry(self, event_type: str, payload: dict, duration_ms: float = 0.0, ram_mb: float = 0.0) -> None:
        event_id = f"evt_{int(time.time() * 1000)}"
        now_str = time.strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute(
            """INSERT INTO telemetry_events
               (event_id, subsystem, latency_ms, ram_mb, status, recorded_at, event_type, payload_json, duration_ms, created_at)
               VALUES (?, ?, ?, ?, 'OK', ?, ?, ?, ?, ?)""",
            (
                event_id,
                payload.get("subsystem", "praxis-os"),
                duration_ms,
                ram_mb,
                now_str,
                event_type,
                json.dumps(payload),
                duration_ms,
                time.time(),
            )
        )
        self.conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None


_db_instance: PraxisDB | None = None


def get_db() -> PraxisDB:
    global _db_instance
    if _db_instance is None:
        _db_instance = PraxisDB()
    return _db_instance


def log_telemetry_event(
    subsystem: str,
    event_type: str,
    latency_ms: float,
    rss_mb: float,
    details: str = "",
) -> None:
    """Fast, non-blocking telemetry event logger writing to both primary and cache DBs."""
    import uuid
    event_id = f"evt_{int(time.time() * 1000)}_{uuid.uuid4().hex[:6]}"
    now_str = time.strftime("%Y-%m-%d %H:%M:%S")
    now_ts = time.time()
    payload_str = json.dumps({"subsystem": subsystem, "details": details})

    db_paths = [PRIMARY_DB, CACHE_DB]
    for p in db_paths:
        try:
            if not p.parent.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(str(p), timeout=0.2) as conn:
                conn.execute(
                    """INSERT OR IGNORE INTO telemetry_events
                       (event_id, subsystem, latency_ms, ram_mb, status, recorded_at, event_type, payload_json, duration_ms, created_at)
                       VALUES (?, ?, ?, ?, 'OK', ?, ?, ?, ?, ?)""",
                    (
                        event_id,
                        subsystem,
                        float(latency_ms),
                        float(rss_mb),
                        now_str,
                        event_type,
                        payload_str,
                        float(latency_ms),
                        now_ts,
                    ),
                )
                conn.commit()
        except Exception:
            pass

