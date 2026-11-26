"""PraXis OS — Core Database Layer (Dual-Sync SQLite WAL Spine).
Maintains primary persistence in XDG data/legacy DB with
automatic dual-sync checkpointing to XDG cache DB.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import time
from pathlib import Path
from typing import Any

from praxis_os import paths

PRIMARY_DB = paths.PRIMARY_DB
CACHE_DB = paths.CACHE_DB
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

-- PraXis OS v4.0 Canonical Control Plane Tables
CREATE TABLE IF NOT EXISTS capability_slots (
    slot_id INTEGER PRIMARY KEY,
    domain TEXT NOT NULL,
    mode TEXT DEFAULT 'auto',
    pinned_adapter_id TEXT DEFAULT '',
    active_adapter_id TEXT DEFAULT '',
    detected_adapters_json TEXT DEFAULT '[]',
    hook_injected INTEGER DEFAULT 1,
    enforcement_status TEXT DEFAULT 'ACTIVE',
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS notebooks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    kind TEXT DEFAULT 'notebook',
    mission_id TEXT DEFAULT '',
    cells_json TEXT DEFAULT '[]',
    tags TEXT DEFAULT '',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS knowledge_items (
    id TEXT PRIMARY KEY,
    notebook_id TEXT DEFAULT '',
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT DEFAULT '',
    source TEXT DEFAULT '',
    tags TEXT DEFAULT '',
    metadata_json TEXT DEFAULT '{}',
    created_at REAL,
    updated_at REAL
);

CREATE VIRTUAL TABLE IF NOT EXISTS fts_knowledge_items USING fts5(
    title, content, tags, kind, content='knowledge_items', content_rowid='rowid'
);

CREATE TRIGGER IF NOT EXISTS knowledge_items_ai AFTER INSERT ON knowledge_items BEGIN
    INSERT INTO fts_knowledge_items(rowid, title, content, tags, kind)
    VALUES (new.rowid, new.title, new.content, new.tags, new.kind);
END;

CREATE TRIGGER IF NOT EXISTS knowledge_items_ad AFTER DELETE ON knowledge_items BEGIN
    INSERT INTO fts_knowledge_items(fts_knowledge_items, rowid, title, content, tags, kind)
    VALUES ('delete', old.rowid, old.title, old.content, old.tags, old.kind);
END;

CREATE TRIGGER IF NOT EXISTS knowledge_items_au AFTER UPDATE ON knowledge_items BEGIN
    INSERT INTO fts_knowledge_items(fts_knowledge_items, rowid, title, content, tags, kind)
    VALUES ('delete', old.rowid, old.title, old.content, old.tags, old.kind);
    INSERT INTO fts_knowledge_items(rowid, title, content, tags, kind)
    VALUES (new.rowid, new.title, new.content, new.tags, new.kind);
END;

CREATE TABLE IF NOT EXISTS undo_snapshots (
    id TEXT PRIMARY KEY,
    mission_id TEXT NOT NULL,
    label TEXT DEFAULT '',
    git_ref TEXT DEFAULT '',
    worktree_path TEXT DEFAULT '',
    db_checkpoint_json TEXT DEFAULT '{}',
    restored INTEGER DEFAULT 0,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS scheduled_automations (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    trigger_type TEXT NOT NULL,
    trigger_expr TEXT NOT NULL,
    mission_template TEXT DEFAULT '',
    enabled INTEGER DEFAULT 1,
    last_run_at REAL DEFAULT 0.0,
    last_status TEXT DEFAULT 'READY',
    run_count INTEGER DEFAULT 0,
    created_at REAL,
    updated_at REAL
);

-- PraXis OS v4.1 Unified Ecosystem Registry (Skills, Instructions, MCPs, ACPs, Webhooks, Plugins, AI Providers, Remote Nodes)
CREATE TABLE IF NOT EXISTS ecosystem_items (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    enabled INTEGER DEFAULT 1,
    config_json TEXT DEFAULT '{}',
    status TEXT DEFAULT 'ACTIVE',
    created_at REAL,
    updated_at REAL
);

-- PraXis OS v5.0 Real Autonomous Factory Tables & System Settings
CREATE TABLE IF NOT EXISTS system_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS factory_runs (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    intent TEXT NOT NULL,
    repo_url TEXT DEFAULT '',
    workspace_path TEXT NOT NULL,
    branch_name TEXT NOT NULL,
    stage TEXT NOT NULL DEFAULT 'plan',
    status TEXT NOT NULL DEFAULT 'awaiting_approval',
    spec_json TEXT DEFAULT '{}',
    preview_url TEXT DEFAULT '',
    preview_port INTEGER DEFAULT 0,
    diff_summary TEXT DEFAULT '',
    test_summary TEXT DEFAULT '',
    error_message TEXT DEFAULT '',
    heal_attempts INTEGER DEFAULT 0,
    max_heal_attempts INTEGER DEFAULT 5,
    github_repo TEXT DEFAULT '',
    hf_space TEXT DEFAULT '',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS factory_steps (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    step_index INTEGER NOT NULL,
    stage TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    detail TEXT DEFAULT '',
    output_log TEXT DEFAULT '',
    duration_ms REAL DEFAULT 0.0,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS factory_artifacts (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    path TEXT NOT NULL,
    summary TEXT DEFAULT '',
    created_at REAL
);

-- PraXis OS v5.2 Multi-Company, Sister-Company, Brand & Team Portfolio Tables
CREATE TABLE IF NOT EXISTS organizations (
    id TEXT PRIMARY KEY,
    parent_org_id TEXT DEFAULT NULL,
    org_type TEXT NOT NULL DEFAULT 'mother',
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    legal_entity TEXT DEFAULT '',
    domain TEXT DEFAULT '',
    github_org TEXT DEFAULT '',
    hf_org TEXT DEFAULT '',
    billing_currency TEXT DEFAULT 'USD',
    status TEXT NOT NULL DEFAULT 'active',
    metadata_json TEXT DEFAULT '{}',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS org_relationships (
    id TEXT PRIMARY KEY,
    source_org_id TEXT NOT NULL,
    target_org_id TEXT NOT NULL,
    relation_type TEXT NOT NULL DEFAULT 'sister_of',
    notes TEXT DEFAULT '',
    created_at REAL
);

CREATE TABLE IF NOT EXISTS brands (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    tagline TEXT DEFAULT '',
    logo_svg TEXT DEFAULT '',
    primary_color TEXT DEFAULT '#00F0FF',
    accent_color TEXT DEFAULT '#3BA1E3',
    typography_json TEXT DEFAULT '{}',
    voice_tone_json TEXT DEFAULT '{}',
    website_url TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS workspace_members (
    id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    handle TEXT NOT NULL,
    email TEXT DEFAULT '',
    github_username TEXT DEFAULT '',
    role TEXT NOT NULL DEFAULT 'owner',
    scope_type TEXT NOT NULL DEFAULT 'global',
    scope_id TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active',
    created_at REAL,
    updated_at REAL
);

CREATE TABLE IF NOT EXISTS org_memberships (
    id TEXT PRIMARY KEY,
    member_id TEXT NOT NULL,
    org_id TEXT NOT NULL,
    brand_id TEXT DEFAULT '',
    role TEXT NOT NULL DEFAULT 'engineer',
    created_at REAL
);

CREATE TABLE IF NOT EXISTS portfolio_audit_log (
    id TEXT PRIMARY KEY,
    actor_id TEXT NOT NULL,
    actor_name TEXT DEFAULT '',
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    org_id TEXT DEFAULT '',
    brand_id TEXT DEFAULT '',
    summary TEXT DEFAULT '',
    details_json TEXT DEFAULT '{}',
    created_at REAL
);

CREATE TABLE IF NOT EXISTS clarifying_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    answer TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS deployments (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    target_url TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending',
    log_excerpt TEXT DEFAULT '',
    created_at REAL
);

CREATE INDEX IF NOT EXISTS idx_deployments_project ON deployments(project_id, created_at);

CREATE INDEX IF NOT EXISTS idx_orgs_parent ON organizations(parent_org_id, org_type);
CREATE INDEX IF NOT EXISTS idx_brands_org ON brands(org_id, status);
CREATE INDEX IF NOT EXISTS idx_audit_created ON portfolio_audit_log(created_at);

CREATE INDEX IF NOT EXISTS idx_ecosystem_category ON ecosystem_items(category, updated_at);
CREATE INDEX IF NOT EXISTS idx_missions_status ON missions(status, updated_at);
CREATE INDEX IF NOT EXISTS idx_knowledge_items_kind ON knowledge_items(kind, updated_at);
CREATE INDEX IF NOT EXISTS idx_undo_snapshots_mission ON undo_snapshots(mission_id, created_at);
CREATE INDEX IF NOT EXISTS idx_automations_enabled ON scheduled_automations(enabled, trigger_type);
"""


class PraxisDB:
    """Core dual-sync SQLite WAL and FTS5 persistence engine for PraXis OS v4.0."""

    V4_MISSION_COLUMNS: dict[str, str] = {
        "title": "TEXT DEFAULT ''",
        "preset": "TEXT DEFAULT 'generic'",
        "autonomy_tier": "TEXT DEFAULT 'balanced'",
        "spec_json": "TEXT DEFAULT '{}'",
        "or_schedule_json": "TEXT DEFAULT '{}'",
        "provenance_hash": "TEXT DEFAULT ''",
        "slsa_level": "INTEGER DEFAULT 3",
    }

    def __init__(self, path: str | Path | None = None):
        if path:
            self.primary_path = Path(path)
            self.cache_path = Path(f"{self.primary_path}.cache")
            self._custom_path = True
        else:
            self.primary_path = PRIMARY_DB
            self.cache_path = CACHE_DB
            self._custom_path = False

        self.primary_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection | None = None
        self._last_sync_time: float = 0.0

    def _apply_v4_migrations(self, conn: sqlite3.Connection) -> None:
        """Idempotently add v4.0 columns to pre-existing tables such as missions."""
        cols = {row[1] for row in conn.execute("PRAGMA table_info(missions)").fetchall()}
        for col_name, col_def in self.V4_MISSION_COLUMNS.items():
            if col_name not in cols:
                conn.execute(f"ALTER TABLE missions ADD COLUMN {col_name} {col_def};")

    def _apply_v52_migrations(self, conn: sqlite3.Connection) -> None:
        """Idempotently add nullable org_id, brand_id, shared_scope to portfolio-linked tables."""
        v52_cols = {
            "org_id": "TEXT DEFAULT NULL",
            "brand_id": "TEXT DEFAULT NULL",
            "shared_scope": "TEXT DEFAULT 'private'",
        }
        for tbl in ("factory_runs", "missions", "knowledge_items", "ecosystem_items", "scheduled_automations"):
            existing = {row[1] for row in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}
            for col_name, col_def in v52_cols.items():
                if col_name not in existing:
                    conn.execute(f"ALTER TABLE {tbl} ADD COLUMN {col_name} {col_def};")

    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            # If primary does not exist but cache does, copy cache to primary
            if not self._custom_path and not self.primary_path.exists() and self.cache_path.exists():
                shutil.copy2(self.cache_path, self.primary_path)

            self._conn = sqlite3.connect(str(self.primary_path), check_same_thread=False, timeout=30.0)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.execute("PRAGMA synchronous=NORMAL;")
            self._conn.execute("PRAGMA busy_timeout=30000;")
            self._conn.executescript(DDL)
            self._apply_v4_migrations(self._conn)
            self._apply_v52_migrations(self._conn)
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

    # ── v4.0 Canonical Control Plane Methods ──────────────────────────────────

    def upsert_capability_slot(
        self,
        slot_id: int,
        domain: str,
        mode: str = "auto",
        pinned_adapter_id: str = "",
        active_adapter_id: str = "",
        detected_adapters: list[dict[str, Any]] | None = None,
        hook_injected: bool = True,
        enforcement_status: str = "ACTIVE",
    ) -> dict[str, Any]:
        """Persist or update one of the 12 universal capability slots."""
        now = time.time()
        detected_json = json.dumps(detected_adapters or [])
        self.conn.execute(
            """INSERT INTO capability_slots
               (slot_id, domain, mode, pinned_adapter_id, active_adapter_id,
                detected_adapters_json, hook_injected, enforcement_status, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slot_id) DO UPDATE SET
                 domain=excluded.domain,
                 mode=excluded.mode,
                 pinned_adapter_id=excluded.pinned_adapter_id,
                 active_adapter_id=excluded.active_adapter_id,
                 detected_adapters_json=excluded.detected_adapters_json,
                 hook_injected=excluded.hook_injected,
                 enforcement_status=excluded.enforcement_status,
                 updated_at=excluded.updated_at""",
            (
                int(slot_id),
                domain,
                mode,
                pinned_adapter_id,
                active_adapter_id,
                detected_json,
                1 if hook_injected else 0,
                enforcement_status,
                now,
            ),
        )
        self.conn.commit()
        return {
            "slot_id": int(slot_id),
            "domain": domain,
            "mode": mode,
            "pinned_adapter_id": pinned_adapter_id,
            "active_adapter_id": active_adapter_id,
            "detected_adapters": detected_adapters or [],
            "hook_injected": bool(hook_injected),
            "enforcement_status": enforcement_status,
            "updated_at": now,
        }

    def list_capability_slots(self) -> list[dict[str, Any]]:
        """List all persisted capability slots ordered by slot_id."""
        rows = self.conn.execute(
            "SELECT slot_id, domain, mode, pinned_adapter_id, active_adapter_id, "
            "detected_adapters_json, hook_injected, enforcement_status, updated_at "
            "FROM capability_slots ORDER BY slot_id ASC"
        ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            item = dict(r)
            try:
                item["detected_adapters"] = json.loads(item.pop("detected_adapters_json", "[]") or "[]")
            except Exception:
                item["detected_adapters"] = []
            item["hook_injected"] = bool(item.get("hook_injected", 1))
            out.append(item)
        return out

    def upsert_notebook(
        self,
        notebook_id: str,
        title: str,
        kind: str = "notebook",
        mission_id: str = "",
        cells: list[dict[str, Any]] | None = None,
        tags: str = "",
    ) -> dict[str, Any]:
        """Create or update an interactive Knowledge Studio notebook."""
        now = time.time()
        cells_json = json.dumps(cells or [])
        self.conn.execute(
            """INSERT INTO notebooks (id, title, kind, mission_id, cells_json, tags, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 title=excluded.title,
                 kind=excluded.kind,
                 mission_id=excluded.mission_id,
                 cells_json=excluded.cells_json,
                 tags=excluded.tags,
                 updated_at=excluded.updated_at""",
            (notebook_id, title, kind, mission_id, cells_json, tags, now, now),
        )
        self.conn.commit()
        return {
            "id": notebook_id,
            "title": title,
            "kind": kind,
            "mission_id": mission_id,
            "cells": cells or [],
            "tags": tags,
            "updated_at": now,
        }

    def list_notebooks(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return persisted notebooks ordered by most recently updated."""
        rows = self.conn.execute(
            "SELECT id, title, kind, mission_id, cells_json, tags, created_at, updated_at "
            "FROM notebooks ORDER BY updated_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            try:
                d["cells"] = json.loads(d.pop("cells_json", "[]") or "[]")
            except Exception:
                d["cells"] = []
            out.append(d)
        return out

    def upsert_knowledge_item(
        self,
        item_id: str,
        kind: str,
        title: str,
        content: str,
        notebook_id: str = "",
        source: str = "local",
        tags: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Insert or update a knowledge item (auto-indexed in fts_knowledge_items)."""
        now = time.time()
        meta_json = json.dumps(metadata or {})
        self.conn.execute(
            """INSERT INTO knowledge_items
               (id, notebook_id, kind, title, content, source, tags, metadata_json, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 notebook_id=excluded.notebook_id,
                 kind=excluded.kind,
                 title=excluded.title,
                 content=excluded.content,
                 source=excluded.source,
                 tags=excluded.tags,
                 metadata_json=excluded.metadata_json,
                 updated_at=excluded.updated_at""",
            (item_id, notebook_id, kind, title, content, source, tags, meta_json, now, now),
        )
        self.conn.commit()
        return {
            "id": item_id,
            "notebook_id": notebook_id,
            "kind": kind,
            "title": title,
            "content": content,
            "source": source,
            "tags": tags,
            "updated_at": now,
        }

    def search_knowledge_items(
        self,
        query: str,
        kind: str | None = None,
        limit: int = 20,
        org_id: str = "",
        brand_id: str = "",
    ) -> list[dict[str, Any]]:
        """Perform sub-millisecond FTS5 lookup over knowledge_items."""
        clean_q = "".join(c if c.isalnum() or c in " _-" else " " for c in query).strip()
        scope_clauses: list[str] = []
        scope_params: list[Any] = []
        if org_id:
            scope_clauses.append("(org_id = ? OR shared_scope IN ('holding_group', 'company'))")
            scope_params.append(org_id)
        if brand_id:
            scope_clauses.append("(brand_id = ? OR shared_scope IN ('holding_group', 'brand'))")
            scope_params.append(brand_id)

        if not clean_q:
            sql = (
                "SELECT id, notebook_id, kind, title, content, source, tags, "
                "org_id, brand_id, shared_scope, updated_at FROM knowledge_items"
            )
            where: list[str] = list(scope_clauses)
            params: list[Any] = list(scope_params)
            if kind:
                where.append("kind = ?")
                params.append(kind)
            if where:
                sql += " WHERE " + " AND ".join(where)
            sql += " ORDER BY updated_at DESC LIMIT ?"
            params.append(limit)
            return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

        terms = [f'"{t}"*' for t in clean_q.split() if t]
        fts_expr = " OR ".join(terms) if terms else f'"{clean_q}"'
        try:
            sql = (
                "SELECT ki.id, ki.notebook_id, ki.kind, ki.title, ki.content, ki.source, ki.tags, "
                "ki.org_id, ki.brand_id, ki.shared_scope, ki.updated_at "
                "FROM knowledge_items ki "
                "JOIN fts_knowledge_items fts ON ki.rowid = fts.rowid "
                "WHERE fts_knowledge_items MATCH ?"
            )
            params = [fts_expr]
            if kind:
                sql += " AND ki.kind = ?"
                params.append(kind)
            if org_id:
                sql += " AND (ki.org_id = ? OR ki.shared_scope IN ('holding_group', 'company'))"
                params.append(org_id)
            if brand_id:
                sql += " AND (ki.brand_id = ? OR ki.shared_scope IN ('holding_group', 'brand'))"
                params.append(brand_id)
            sql += " LIMIT ?"
            params.append(limit)
            return [dict(r) for r in self.conn.execute(sql, params).fetchall()]
        except Exception:
            sql = (
                "SELECT id, notebook_id, kind, title, content, source, tags, "
                "org_id, brand_id, shared_scope, updated_at "
                "FROM knowledge_items WHERE (title LIKE ? OR content LIKE ?)"
            )
            params = [f"%{query}%", f"%{query}%", *scope_params]
            for cl in scope_clauses:
                sql += f" AND {cl}"
            if kind:
                sql += " AND kind = ?"
                params.append(kind)
            sql += " LIMIT ?"
            params.append(limit)
            return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def create_undo_snapshot(
        self,
        snapshot_id: str,
        mission_id: str,
        label: str = "",
        git_ref: str = "HEAD",
        worktree_path: str = "",
        db_checkpoint: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Record an atomic Git + SQLite undo snapshot for 1-click visual rollback."""
        now = time.time()
        cp_json = json.dumps(db_checkpoint or {})
        self.conn.execute(
            """INSERT OR REPLACE INTO undo_snapshots
               (id, mission_id, label, git_ref, worktree_path, db_checkpoint_json, restored, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 0, ?)""",
            (snapshot_id, mission_id, label, git_ref, worktree_path, cp_json, now),
        )
        self.conn.commit()
        return {
            "id": snapshot_id,
            "mission_id": mission_id,
            "label": label,
            "git_ref": git_ref,
            "worktree_path": worktree_path,
            "restored": False,
            "created_at": now,
        }

    def list_undo_snapshots(self, mission_id: str | None = None, limit: int = 25) -> list[dict[str, Any]]:
        """List undo snapshots optionally filtered by mission_id."""
        if mission_id:
            rows = self.conn.execute(
                "SELECT id, mission_id, label, git_ref, worktree_path, db_checkpoint_json, restored, created_at "
                "FROM undo_snapshots WHERE mission_id = ? ORDER BY created_at DESC LIMIT ?",
                (mission_id, limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT id, mission_id, label, git_ref, worktree_path, db_checkpoint_json, restored, created_at "
                "FROM undo_snapshots ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["restored"] = bool(d.get("restored", 0))
            try:
                d["db_checkpoint"] = json.loads(d.pop("db_checkpoint_json", "{}") or "{}")
            except Exception:
                d["db_checkpoint"] = {}
            out.append(d)
        return out

    def mark_undo_restored(self, snapshot_id: str) -> bool:
        """Mark an undo snapshot as restored."""
        cur = self.conn.execute("UPDATE undo_snapshots SET restored = 1 WHERE id = ?", (snapshot_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def upsert_automation(
        self,
        automation_id: str,
        name: str,
        trigger_type: str,
        trigger_expr: str,
        mission_template: str = "",
        enabled: bool = True,
    ) -> dict[str, Any]:
        """Register or update a background scheduled/event automation rule."""
        now = time.time()
        self.conn.execute(
            """INSERT INTO scheduled_automations
               (id, name, trigger_type, trigger_expr, mission_template, enabled, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 name=excluded.name,
                 trigger_type=excluded.trigger_type,
                 trigger_expr=excluded.trigger_expr,
                 mission_template=excluded.mission_template,
                 enabled=excluded.enabled,
                 updated_at=excluded.updated_at""",
            (automation_id, name, trigger_type, trigger_expr, mission_template, 1 if enabled else 0, now, now),
        )
        self.conn.commit()
        return {
            "id": automation_id,
            "name": name,
            "trigger_type": trigger_type,
            "trigger_expr": trigger_expr,
            "mission_template": mission_template,
            "enabled": bool(enabled),
            "updated_at": now,
        }

    def list_automations(self, enabled_only: bool = False, org_id: str = "", brand_id: str = "") -> list[dict[str, Any]]:
        """List registered automations sorted by updated_at desc."""
        sql = (
            "SELECT id, name, trigger_type, trigger_expr, mission_template, enabled, "
            "last_run_at, last_status, run_count, org_id, brand_id, shared_scope, created_at, updated_at FROM scheduled_automations"
        )
        where: list[str] = []
        params: list[Any] = []
        if enabled_only:
            where.append("enabled = 1")
        if org_id:
            where.append("(org_id = ? OR shared_scope IN ('holding_group', 'company'))")
            params.append(org_id)
        if brand_id:
            where.append("(brand_id = ? OR shared_scope IN ('holding_group', 'brand'))")
            params.append(brand_id)
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY updated_at DESC"
        rows = self.conn.execute(sql, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["enabled"] = bool(d.get("enabled", 1))
            out.append(d)
        return out

    def delete_automation(self, automation_id: str) -> bool:
        """Delete a scheduled automation rule by id."""
        cur = self.conn.execute("DELETE FROM scheduled_automations WHERE id = ?", (automation_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def mark_automation_run(self, automation_id: str, status: str = "OK") -> dict[str, Any] | None:
        """Increment run_count and record last_run_at for an automation."""
        now = time.time()
        self.conn.execute(
            "UPDATE scheduled_automations SET last_run_at = ?, last_status = ?, run_count = run_count + 1, updated_at = ? WHERE id = ?",
            (now, status, now, automation_id),
        )
        self.conn.commit()
        row = self.conn.execute("SELECT * FROM scheduled_automations WHERE id = ?", (automation_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["enabled"] = bool(d.get("enabled", 1))
        return d

    def delete_knowledge_item(self, item_id: str) -> bool:
        """Delete a knowledge item (triggers update fts_knowledge_items automatically)."""
        cur = self.conn.execute("DELETE FROM knowledge_items WHERE id = ?", (item_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def get_notebook(self, notebook_id: str) -> dict[str, Any] | None:
        """Fetch a single notebook by id."""
        row = self.conn.execute(
            "SELECT id, title, kind, mission_id, cells_json, tags, created_at, updated_at FROM notebooks WHERE id = ?",
            (notebook_id,),
        ).fetchone()
        if not row:
            return None
        d = dict(row)
        try:
            d["cells"] = json.loads(d.get("cells_json") or "[]")
        except Exception:
            d["cells"] = []
        return d

    def delete_notebook(self, notebook_id: str) -> bool:
        """Delete a notebook by id."""
        cur = self.conn.execute("DELETE FROM notebooks WHERE id = ?", (notebook_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def get_mission(self, mission_id: str) -> dict[str, Any] | None:
        """Fetch a single project/mission by id."""
        row = self.conn.execute("SELECT * FROM missions WHERE id = ?", (mission_id,)).fetchone()
        return dict(row) if row else None

    def update_mission(self, mission_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        """Update allowed mutable fields of an existing project/mission."""
        allowed = {"objective", "title", "preset", "autonomy_tier", "status", "spec_json", "or_schedule_json"}
        pairs = [(k, v) for k, v in updates.items() if k in allowed]
        if not pairs:
            return self.get_mission(mission_id)
        sets = ", ".join(f"{k} = ?" for k, _ in pairs) + ", updated_at = ?"
        vals = [v for _, v in pairs] + [time.time(), mission_id]
        self.conn.execute(f"UPDATE missions SET {sets} WHERE id = ?", vals)
        self.conn.commit()
        return self.get_mission(mission_id)

    def delete_mission(self, mission_id: str) -> bool:
        """Delete a project/mission by id."""
        cur = self.conn.execute("DELETE FROM missions WHERE id = ?", (mission_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def upsert_ecosystem_item(
        self,
        item_id: str,
        category: str,
        name: str,
        config: dict[str, Any] | None = None,
        enabled: bool = True,
        status: str = "ACTIVE",
    ) -> dict[str, Any]:
        """Create or update an ecosystem entity (skill, instruction, mcp, acp, webhook, plugin, provider, remote)."""
        now = time.time()
        cfg_json = json.dumps(config or {})
        self.conn.execute(
            """INSERT INTO ecosystem_items
               (id, category, name, enabled, config_json, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 category=excluded.category,
                 name=excluded.name,
                 enabled=excluded.enabled,
                 config_json=excluded.config_json,
                 status=excluded.status,
                 updated_at=excluded.updated_at""",
            (item_id, category, name, 1 if enabled else 0, cfg_json, status, now, now),
        )
        self.conn.commit()
        return {
            "id": item_id,
            "category": category,
            "name": name,
            "enabled": bool(enabled),
            "config": config or {},
            "status": status,
            "updated_at": now,
        }

    def list_ecosystem_items(self, category: str | None = None) -> list[dict[str, Any]]:
        """List ecosystem items optionally filtered by category."""
        sql = "SELECT id, category, name, enabled, config_json, status, created_at, updated_at FROM ecosystem_items"
        params: tuple[Any, ...] = ()
        if category:
            sql += " WHERE category = ?"
            params = (category,)
        sql += " ORDER BY updated_at DESC"
        rows = self.conn.execute(sql, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["enabled"] = bool(d.get("enabled", 1))
            try:
                d["config"] = json.loads(d.pop("config_json", "{}") or "{}")
            except Exception:
                d["config"] = {}
            out.append(d)
        return out

    def get_ecosystem_item(self, item_id: str) -> dict[str, Any] | None:
        """Fetch a single ecosystem item by id."""
        row = self.conn.execute(
            "SELECT id, category, name, enabled, config_json, status, created_at, updated_at FROM ecosystem_items WHERE id = ?",
            (item_id,),
        ).fetchone()
        if not row:
            return None
        d = dict(row)
        d["enabled"] = bool(d.get("enabled", 1))
        try:
            d["config"] = json.loads(d.pop("config_json", "{}") or "{}")
        except Exception:
            d["config"] = {}
        return d

    def delete_ecosystem_item(self, item_id: str) -> bool:
        """Delete an ecosystem item by id."""
        cur = self.conn.execute("DELETE FROM ecosystem_items WHERE id = ?", (item_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    # --- PraXis OS v5.0 System Settings & Factory Run Helpers ---

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM system_settings WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO system_settings (key, value, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (key, value, time.time()),
        )
        self.conn.commit()

    def upsert_factory_run(self, run: dict[str, Any]) -> dict[str, Any]:
        now = time.time()
        spec_json = json.dumps(run.get("spec") or {}) if isinstance(run.get("spec"), dict) else str(run.get("spec_json") or "{}")
        self.conn.execute(
            """INSERT INTO factory_runs
               (id, title, intent, repo_url, workspace_path, branch_name, stage, status,
                spec_json, preview_url, preview_port, diff_summary, test_summary,
                error_message, heal_attempts, max_heal_attempts, github_repo, hf_space,
                org_id, brand_id, shared_scope, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 title = excluded.title,
                 intent = excluded.intent,
                 repo_url = excluded.repo_url,
                 workspace_path = excluded.workspace_path,
                 branch_name = excluded.branch_name,
                 stage = excluded.stage,
                 status = excluded.status,
                 spec_json = excluded.spec_json,
                 preview_url = excluded.preview_url,
                 preview_port = excluded.preview_port,
                 diff_summary = excluded.diff_summary,
                 test_summary = excluded.test_summary,
                 error_message = excluded.error_message,
                 heal_attempts = excluded.heal_attempts,
                 max_heal_attempts = excluded.max_heal_attempts,
                 github_repo = excluded.github_repo,
                 hf_space = excluded.hf_space,
                 org_id = COALESCE(excluded.org_id, factory_runs.org_id),
                 brand_id = COALESCE(excluded.brand_id, factory_runs.brand_id),
                 shared_scope = COALESCE(excluded.shared_scope, factory_runs.shared_scope),
                 updated_at = excluded.updated_at""",
            (
                str(run["id"]),
                str(run.get("title") or "Untitled Product"),
                str(run.get("intent") or ""),
                str(run.get("repo_url") or ""),
                str(run.get("workspace_path") or ""),
                str(run.get("branch_name") or "main"),
                str(run.get("stage") or "plan"),
                str(run.get("status") or "awaiting_approval"),
                spec_json,
                str(run.get("preview_url") or ""),
                int(run.get("preview_port") or 0),
                str(run.get("diff_summary") or ""),
                str(run.get("test_summary") or ""),
                str(run.get("error_message") or ""),
                int(run.get("heal_attempts") or 0),
                int(run.get("max_heal_attempts") or 5),
                str(run.get("github_repo") or ""),
                str(run.get("hf_space") or ""),
                run.get("org_id") or None,
                run.get("brand_id") or None,
                str(run.get("shared_scope") or "private"),
                float(run.get("created_at") or now),
                now,
            ),
        )
        self.conn.commit()
        return self.get_factory_run(str(run["id"])) or run

    def get_factory_run(self, run_id: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM factory_runs WHERE id = ?", (run_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        try:
            d["spec"] = json.loads(d.get("spec_json") or "{}")
        except Exception:
            d["spec"] = {}
        return d

    def list_factory_runs(self, limit: int = 50, org_id: str = "", brand_id: str = "") -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if org_id:
            clauses.append("(org_id = ? OR shared_scope = 'holding_group')")
            params.append(org_id)
        if brand_id:
            clauses.append("(brand_id = ? OR shared_scope IN ('company', 'holding_group'))")
            params.append(brand_id)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(int(limit))
        rows = self.conn.execute(
            f"SELECT * FROM factory_runs{where} ORDER BY updated_at DESC LIMIT ?", tuple(params)
        ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            try:
                d["spec"] = json.loads(d.get("spec_json") or "{}")
            except Exception:
                d["spec"] = {}
            out.append(d)
        return out

    def delete_factory_run(self, run_id: str) -> bool:
        self.conn.execute("DELETE FROM factory_steps WHERE run_id = ?", (run_id,))
        self.conn.execute("DELETE FROM factory_artifacts WHERE run_id = ?", (run_id,))
        cur = self.conn.execute("DELETE FROM factory_runs WHERE id = ?", (run_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def add_factory_step(
        self,
        run_id: str,
        step_index: int,
        stage: str,
        title: str,
        status: str = "completed",
        detail: str = "",
        output_log: str = "",
        duration_ms: float = 0.0,
    ) -> dict[str, Any]:
        import uuid
        step_id = f"step_{run_id}_{step_index}_{uuid.uuid4().hex[:6]}"
        now = time.time()
        self.conn.execute(
            """INSERT INTO factory_steps
               (id, run_id, step_index, stage, title, status, detail, output_log, duration_ms, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (step_id, run_id, int(step_index), stage, title, status, detail, output_log, float(duration_ms), now),
        )
        self.conn.commit()
        return {
            "id": step_id,
            "run_id": run_id,
            "step_index": step_index,
            "stage": stage,
            "title": title,
            "status": status,
            "detail": detail,
            "output_log": output_log,
            "duration_ms": duration_ms,
            "created_at": now,
        }

    def list_factory_steps(self, run_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM factory_steps WHERE run_id = ? ORDER BY step_index ASC, created_at ASC",
            (run_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def add_factory_artifact(
        self, run_id: str, kind: str, path: str, summary: str = ""
    ) -> dict[str, Any]:
        import uuid
        art_id = f"art_{run_id}_{uuid.uuid4().hex[:6]}"
        now = time.time()
        self.conn.execute(
            "INSERT INTO factory_artifacts (id, run_id, kind, path, summary, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (art_id, run_id, kind, path, summary, now),
        )
        self.conn.commit()
        return {"id": art_id, "run_id": run_id, "kind": kind, "path": path, "summary": summary, "created_at": now}

    def list_factory_artifacts(self, run_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM factory_artifacts WHERE run_id = ? ORDER BY created_at ASC",
            (run_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def create_clarifying_question(self, question: str) -> dict[str, Any]:
        cur = self.conn.execute(
            "INSERT INTO clarifying_questions (question, status) VALUES (?, 'pending')",
            (question,),
        )
        self.conn.commit()
        row = self.conn.execute(
            "SELECT id, question, status, answer, created_at, updated_at FROM clarifying_questions WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return dict(row) if row else {"id": cur.lastrowid, "question": question, "status": "pending"}

    def list_clarifying_questions(self, status: str | None = "pending") -> list[dict[str, Any]]:
        if status:
            rows = self.conn.execute(
                "SELECT id, question, status, answer, created_at, updated_at "
                "FROM clarifying_questions WHERE status = ? ORDER BY id DESC",
                (status,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT id, question, status, answer, created_at, updated_at "
                "FROM clarifying_questions ORDER BY id DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def answer_clarifying_question(self, question_id: int, answer: str) -> dict[str, Any] | None:
        self.conn.execute(
            "UPDATE clarifying_questions SET answer = ?, status = 'answered', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (answer, question_id),
        )
        self.conn.commit()
        row = self.conn.execute(
            "SELECT id, question, status, answer, created_at, updated_at FROM clarifying_questions WHERE id = ?",
            (question_id,),
        ).fetchone()
        return dict(row) if row else None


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

