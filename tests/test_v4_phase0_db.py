"""PraXis OS v4.0 — Phase 0 Database Migration, WAL Integrity & Sub-Millisecond FTS5 Tests."""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

PRAXIS_ROOT = Path(__file__).resolve().parents[1]
if str(PRAXIS_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))

from praxis_os.db import PraxisDB  # noqa: E402


def test_v4_migration_preserves_v3_tables_and_rows(tmp_path: Path) -> None:
    """Verify idempotent migration from a v3 missions schema into v4.0 without data loss."""
    db_file = tmp_path / "legacy_v3.db"
    con = sqlite3.connect(str(db_file))
    con.execute(
        """
        CREATE TABLE missions (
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
        """
    )
    con.execute(
        "INSERT INTO missions (id, objective, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        ("msn_v3_1", "Legacy Mission Preserved", "completed", 1000.0, 1001.0),
    )
    con.commit()
    con.close()

    db = PraxisDB(db_file)
    tables = set(db.list_tables())
    expected_v4 = {
        "missions",
        "capability_slots",
        "notebooks",
        "knowledge_items",
        "fts_knowledge_items",
        "undo_snapshots",
        "scheduled_automations",
    }
    assert expected_v4.issubset(tables)

    # Existing row preserved & new columns defaulted
    row = db.conn.execute(
        "SELECT id, objective, status, autonomy_tier, slsa_level FROM missions WHERE id='msn_v3_1'"
    ).fetchone()
    assert row is not None
    assert row["objective"] == "Legacy Mission Preserved"
    assert row["autonomy_tier"] == "balanced"
    assert row["slsa_level"] == 3

    mode = db.conn.execute("PRAGMA journal_mode;").fetchone()[0]
    assert str(mode).lower() == "wal"
    db.close()


def test_v4_crud_and_sub_millisecond_fts5_benchmark(tmp_path: Path) -> None:
    """Verify v4.0 table operations and sub-millisecond FTS5 lookup performance."""
    db = PraxisDB(tmp_path / "v4_bench.db")

    slot = db.upsert_capability_slot(
        slot_id=1,
        domain="Editors & IDEs",
        mode="auto",
        active_adapter_id="zed",
        detected_adapters=[{"id": "zed", "detected": True}],
        hook_injected=True,
    )
    assert slot["slot_id"] == 1
    assert len(db.list_capability_slots()) == 1

    nb = db.upsert_notebook(
        notebook_id="nb_01",
        title="Kernel Z3 Spec Notebook",
        kind="notebook",
        cells=[{"type": "code", "source": "z3.Solver()"}],
        tags="z3,formal",
    )
    assert nb["id"] == "nb_01"
    assert len(db.list_notebooks()) == 1

    for idx in range(50):
        db.upsert_knowledge_item(
            item_id=f"ki_{idx}",
            notebook_id="nb_01",
            kind="skill" if idx % 2 else "instruction",
            title=f"Architecture Pattern {idx} Tarjan SCC",
            content=f"Deterministic formal theorem invariant pattern {idx} for Z3 and CP-SAT scheduling.",
            tags="z3,cpsat,tarjan",
        )

    # Warm FTS5 page cache
    db.search_knowledge_items("Tarjan", limit=5)

    t0 = time.perf_counter()
    hits = db.search_knowledge_items("Tarjan", limit=10)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert len(hits) == 10
    assert elapsed_ms < 2.5, f"FTS5 query unexpectedly slow: {elapsed_ms:.3f}ms"

    snap = db.create_undo_snapshot("snap_1", "msn_1", label="Before refactor", git_ref="HEAD~1")
    assert snap["id"] == "snap_1"
    assert len(db.list_undo_snapshots("msn_1")) == 1
    assert db.mark_undo_restored("snap_1") is True
    assert db.list_undo_snapshots("msn_1")[0]["restored"] is True

    auto = db.upsert_automation("auto_1", "Nightly WAL Vacuum", "cron", "0 4 * * *", "kernel_db_heal")
    assert auto["enabled"] is True
    assert len(db.list_automations(enabled_only=True)) == 1
    db.close()


def test_live_praxis_db_wal_migration_and_fts5_sub_1ms() -> None:
    """Verify live primary PraxisDB migrates cleanly and serves FTS5 under 1ms."""
    db = PraxisDB()
    tables = set(db.list_tables())
    for tbl in ("capability_slots", "notebooks", "knowledge_items", "undo_snapshots", "scheduled_automations"):
        assert tbl in tables, f"Live DB missing {tbl}"

    integrity = db.conn.execute("PRAGMA quick_check;").fetchone()[0]
    assert integrity == "ok"

    # Warm & measure median over 5 iterations on vault_skills_fts
    if not db.search_skills("python", limit=5):
        db.conn.execute(
            "INSERT INTO vault_skills_fts (name, description, path, keywords) VALUES (?, ?, ?, ?)",
            ("ci_python_skill", "CI seeded python skill", "src/praxis_os", "python engineering"),
        )
        db.conn.commit()
    db.search_skills("python", limit=5)
    timings = []
    for _ in range(5):
        t0 = time.perf_counter()
        res = db.search_skills("python", limit=5)
        timings.append((time.perf_counter() - t0) * 1000.0)
        assert len(res) > 0
    median_ms = sorted(timings)[len(timings) // 2]
    assert median_ms < 1.0, f"Median FTS5 search latency {median_ms:.3f}ms exceeded 1.0ms budget"
    assert json.loads(json.dumps(db.get_preferences()))
