"""PraXis OS — Core Database Layer (16-table SQLite WAL)"""
from __future__ import annotations
import sqlite3
import time
import os
import shutil
from pathlib import Path

DB_PATH = Path(os.environ.get("PRAXIS_DB", "/cache/praxis/praxis_os.db"))
LEGACY_DB = Path.home() / ".gemini/config/memory/autonomy_kernel.db"
SEMANTIC_DB = Path.home() / ".gemini/config/memory/semantic_cache.db"

DDL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    spec_yaml TEXT,
    created_at REAL DEFAULT (unixepoch('now','subsec')),
    updated_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS memory_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    content TEXT NOT NULL,
    tags TEXT DEFAULT '[]',
    confidence REAL DEFAULT 1.0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS world_model_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    target TEXT NOT NULL,
    relation TEXT NOT NULL,
    weight REAL DEFAULT 1.0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS evidence_store (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gate INTEGER NOT NULL,
    artifact_hash TEXT,
    evidence_json TEXT DEFAULT '{}',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS evaluation_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mission_id INTEGER,
    gate_id INTEGER NOT NULL,
    score REAL NOT NULL,
    details TEXT DEFAULT '{}',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS blackboard (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE NOT NULL,
    value TEXT NOT NULL,
    agent_id TEXT DEFAULT 'system',
    updated_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS strategies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    genome TEXT NOT NULL,
    description TEXT,
    confidence REAL DEFAULT 0.5,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS benchmarks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cmd TEXT NOT NULL,
    duration_ms REAL NOT NULL,
    peak_ram_mb REAL NOT NULL,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS budget_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider TEXT NOT NULL,
    tokens_used INTEGER DEFAULT 0,
    tokens_budget INTEGER DEFAULT 1000000,
    cost_usd REAL DEFAULT 0.0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS file_ownership_locks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    locked_at REAL DEFAULT (unixepoch('now','subsec')),
    ttl_seconds INTEGER DEFAULT 3600,
    UNIQUE(file_path)
);

CREATE TABLE IF NOT EXISTS sop_library (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    steps_json TEXT DEFAULT '[]',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS cowork_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT UNIQUE NOT NULL,
    agents_json TEXT DEFAULT '[]',
    canvas_json TEXT DEFAULT '{}',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS dag_workflows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workflow_id TEXT UNIQUE NOT NULL,
    dag_json TEXT DEFAULT '{}',
    status TEXT DEFAULT 'pending',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS knowledge_base_docs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    tags TEXT DEFAULT '[]',
    fts_indexed INTEGER DEFAULT 0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS prompt_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    template TEXT NOT NULL,
    variables_json TEXT DEFAULT '[]',
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

CREATE TABLE IF NOT EXISTS telemetry_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    payload_json TEXT DEFAULT '{}',
    duration_ms REAL DEFAULT 0.0,
    ram_mb REAL DEFAULT 0.0,
    created_at REAL DEFAULT (unixepoch('now','subsec'))
);

-- FTS5 virtual tables for fast search
CREATE VIRTUAL TABLE IF NOT EXISTS fts_knowledge USING fts5(
    title, content, tags, content='knowledge_base_docs', content_rowid='id'
);
CREATE VIRTUAL TABLE IF NOT EXISTS fts_memory USING fts5(
    type, content, tags, content='memory_records', content_rowid='id'
);
CREATE VIRTUAL TABLE IF NOT EXISTS fts_sop USING fts5(
    name, description, steps_json, content='sop_library', content_rowid='id'
);
"""


class PraxisDB:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path or DB_PATH)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection | None = None

    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.path), check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.executescript(DDL)
            self._conn.commit()
        return self._conn

    @property
    def conn(self) -> sqlite3.Connection:
        return self.connect()

    def list_tables(self) -> list[str]:
        cur = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'fts_%'"
        )
        return [row[0] for row in cur.fetchall()]

    def blackboard_write(self, key: str, value: str, agent_id: str = "system") -> None:
        self.conn.execute(
            "INSERT INTO blackboard(key,value,agent_id,updated_at) VALUES(?,?,?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, agent_id=excluded.agent_id, updated_at=excluded.updated_at",
            (key, value, agent_id, time.time()),
        )
        self.conn.commit()

    def blackboard_read(self, key: str) -> str | None:
        cur = self.conn.execute("SELECT value FROM blackboard WHERE key=?", (key,))
        row = cur.fetchone()
        return row[0] if row else None

    def search_memory(self, query: str, limit: int = 10) -> list[dict]:
        try:
            cur = self.conn.execute(
                "SELECT m.id, m.type, m.content, m.tags, m.confidence FROM fts_memory f "
                "JOIN memory_records m ON f.rowid = m.id WHERE fts_memory MATCH ? LIMIT ?",
                (query, limit),
            )
            return [dict(r) for r in cur.fetchall()]
        except Exception:
            cur = self.conn.execute(
                "SELECT id, type, content, tags, confidence FROM memory_records "
                "WHERE content LIKE ? LIMIT ?",
                (f"%{query}%", limit),
            )
            return [dict(r) for r in cur.fetchall()]

    def log_telemetry(self, event_type: str, payload: dict, duration_ms: float = 0.0, ram_mb: float = 0.0) -> None:
        import json
        self.conn.execute(
            "INSERT INTO telemetry_events(event_type, payload_json, duration_ms, ram_mb) VALUES(?,?,?,?)",
            (event_type, json.dumps(payload), duration_ms, ram_mb),
        )
        self.conn.commit()

    def migrate_from_legacy(self) -> dict:
        """Copy records from autonomy_kernel.db if it exists and hasn't been migrated."""
        result = {"migrated": False, "tables": [], "records": 0}
        if not LEGACY_DB.exists():
            return result

        already = self.blackboard_read("legacy_migration_done")
        if already:
            result["migrated"] = True
            result["note"] = "Already migrated"
            return result

        try:
            src = sqlite3.connect(str(LEGACY_DB))
            src.row_factory = sqlite3.Row
            src_tables = [r[0] for r in src.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()]

            dst_tables = self.list_tables()
            imported = 0

            for tbl in src_tables:
                if tbl in dst_tables:
                    try:
                        rows = src.execute(f"SELECT * FROM {tbl}").fetchall()  # noqa: S608
                        if rows:
                            cols = rows[0].keys()
                            placeholders = ",".join("?" * len(cols))
                            col_names = ",".join(cols)
                            self.conn.executemany(
                                f"INSERT OR IGNORE INTO {tbl}({col_names}) VALUES({placeholders})",  # noqa: S608
                                [tuple(r) for r in rows],
                            )
                            self.conn.commit()
                            imported += len(rows)
                            result["tables"].append(tbl)
                    except Exception as e:
                        result.setdefault("errors", []).append(f"{tbl}: {e}")
            src.close()

            self.blackboard_write("legacy_migration_done", str(time.time()))
            result["migrated"] = True
            result["records"] = imported
        except Exception as e:
            result["error"] = str(e)

        return result

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None


# Singleton
_db: PraxisDB | None = None


def get_db() -> PraxisDB:
    global _db
    if _db is None:
        _db = PraxisDB()
    return _db
