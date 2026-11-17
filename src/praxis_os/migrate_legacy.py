"""PraXis OS — Deterministic Legacy Migration & Dual-Sync Engine.
Migrates all 16 tables from autonomy_kernel.db and all 4,376+ rows from semantic_cache.db
into ~/.gemini/config/memory/praxis_os.db and /cache/praxis/praxis_os.db.
"""
from __future__ import annotations
import os
import shutil
import sqlite3
import sys
import time
from pathlib import Path

PRIMARY_DB = Path.home() / ".gemini/config/memory/praxis_os.db"
CACHE_DB = Path("/cache/praxis/praxis_os.db")
LEGACY_KERNEL_DB = Path.home() / ".gemini/config/memory/autonomy_kernel.db"
LEGACY_CACHE_DB = Path.home() / ".gemini/config/memory/semantic_cache.db"


def migrate_all():
    print(f"[MIGRATE] Primary target: {PRIMARY_DB}")
    print(f"[MIGRATE] Cache target: {CACHE_DB}")

    PRIMARY_DB.parent.mkdir(parents=True, exist_ok=True)
    CACHE_DB.parent.mkdir(parents=True, exist_ok=True)

    # First, checkpoint autonomy_kernel.db if wal exists
    if (Path.home() / ".gemini/config/memory/autonomy_kernel.db-wal").exists():
        try:
            conn_ak = sqlite3.connect(str(LEGACY_KERNEL_DB))
            conn_ak.execute("PRAGMA wal_checkpoint(FULL);")
            conn_ak.close()
            print("[MIGRATE] Checkpointed legacy autonomy_kernel.db-wal")
        except Exception as e:
            print(f"[WARN] Failed checkpointing legacy db: {e}")

    # Connect to primary DB
    pconn = sqlite3.connect(str(PRIMARY_DB))
    pconn.execute("PRAGMA journal_mode=WAL;")
    pconn.execute("PRAGMA synchronous=NORMAL;")

    # 1. Migrate all tables from autonomy_kernel.db
    if LEGACY_KERNEL_DB.exists():
        print(f"[MIGRATE] Connecting to legacy kernel db: {LEGACY_KERNEL_DB}")
        kconn = sqlite3.connect(str(LEGACY_KERNEL_DB))
        kconn.row_factory = sqlite3.Row

        # Get all non-internal tables
        tables = [
            r[0] for r in kconn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        ]

        for tbl in tables:
            # Get table DDL
            ddl_row = kconn.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (tbl,)
            ).fetchone()
            if not ddl_row or not ddl_row[0]:
                continue
            ddl = ddl_row[0]

            # Create table in primary if not exists
            ddl_if_not_exists = ddl.replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1)
            try:
                pconn.execute(ddl_if_not_exists)
            except sqlite3.OperationalError:
                pass

            # Copy rows
            rows = kconn.execute(f'SELECT * FROM "{tbl}"').fetchall()  # noqa: S608
            if rows:
                cols = rows[0].keys()
                placeholders = ",".join("?" * len(cols))
                col_names = ",".join([f'"{c}"' for c in cols])
                sql = f'INSERT OR REPLACE INTO "{tbl}" ({col_names}) VALUES ({placeholders})'
                pconn.executemany(sql, [tuple(r) for r in rows])
                pconn.commit()
                print(f"[MIGRATE] Table {tbl}: copied {len(rows)} rows")
            else:
                print(f"[MIGRATE] Table {tbl}: 0 rows (schema created)")

        # Also copy indexes
        indexes = kconn.execute(
            "SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
        ).fetchall()
        for idx in indexes:
            try:
                pconn.execute(idx[0])
            except Exception:
                pass
        pconn.commit()
        kconn.close()

    # 2. Migrate vault_skills_fts from semantic_cache.db
    if LEGACY_CACHE_DB.exists():
        print(f"[MIGRATE] Connecting to legacy semantic cache db: {LEGACY_CACHE_DB}")
        sconn = sqlite3.connect(str(LEGACY_CACHE_DB))
        sconn.row_factory = sqlite3.Row

        # Create vault_skills_fts virtual table if not exists
        pconn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS vault_skills_fts USING fts5(
                name,
                description,
                path UNINDEXED,
                keywords
            );
        """)

        # Check existing count in primary
        try:
            curr_count = pconn.execute("SELECT count(*) FROM vault_skills_fts").fetchone()[0]
        except Exception:
            curr_count = 0

        if curr_count < 4000:
            try:
                # Query all rows from legacy vault_skills_fts
                srows = sconn.execute("SELECT name, description, path, keywords FROM vault_skills_fts").fetchall()
                if srows:
                    pconn.execute("DELETE FROM vault_skills_fts;")
                    pconn.executemany(
                        "INSERT INTO vault_skills_fts (name, description, path, keywords) VALUES (?, ?, ?, ?)",
                        [tuple(r) for r in srows]
                    )
                    pconn.commit()
                    print(f"[MIGRATE] vault_skills_fts: copied {len(srows)} skills/entries")
            except Exception as e:
                print(f"[WARN] Error copying vault_skills_fts: {e}")
        else:
            print(f"[MIGRATE] vault_skills_fts already has {curr_count} rows, skipping copy")

        sconn.close()

    # Ensure FTS tables for knowledge_base_docs, memory_records, and sop_library exist
    pconn.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_knowledge USING fts5(
            title, content, tags, content='knowledge_base_docs', content_rowid='rowid'
        );
    """)
    pconn.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_memory USING fts5(
            summary, root_cause, fix_or_pattern, content='memory_records', content_rowid='rowid'
        );
    """)
    pconn.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS fts_sop USING fts5(
            title, trigger_keywords, steps_json, content='sop_library', content_rowid='rowid'
        );
    """)
    pconn.commit()

    # Run optimize on all FTS tables
    try:
        pconn.execute("INSERT INTO vault_skills_fts(vault_skills_fts) VALUES('optimize');")
        pconn.commit()
    except Exception:
        pass

    pconn.close()

    # 3. Dual-sync to CACHE_DB (/cache/praxis/praxis_os.db)
    print(f"[MIGRATE] Synchronizing primary database to cache: {CACHE_DB}")
    # Use SQLite backup API for a clean, consistent snapshot
    src_conn = sqlite3.connect(str(PRIMARY_DB))
    dst_conn = sqlite3.connect(str(CACHE_DB))
    with dst_conn:
        src_conn.backup(dst_conn)
    dst_conn.execute("PRAGMA journal_mode=WAL;")
    dst_conn.execute("PRAGMA synchronous=NORMAL;")
    dst_conn.commit()
    dst_conn.close()
    src_conn.close()

    print("[MIGRATE] Dual-sync complete.")

    # 4. Verification report
    verify_report()
    return {"status": "SUCCESS", "primary_db": str(PRIMARY_DB), "cache_db": str(CACHE_DB), "migrated": True}


def verify_report():
    print("\n=== MIGRATION VERIFICATION REPORT ===")
    for name, p in [("Primary DB (~/.gemini/config/memory/praxis_os.db)", PRIMARY_DB),
                    ("Cache DB (/cache/praxis/praxis_os.db)", CACHE_DB)]:
        if not p.exists():
            print(f"{name}: NOT FOUND!")
            continue
        conn = sqlite3.connect(str(p))
        tables = [
            r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '%_data' AND name NOT LIKE '%_idx' AND name NOT LIKE '%_content' AND name NOT LIKE '%_docsize' AND name NOT LIKE '%_config'"
            ).fetchall()
        ]
        print(f"\n{name} (size: {p.stat().st_size / 1024 / 1024:.2f} MB):")
        print(f"Total active tables: {len(tables)}")
        for t in sorted(tables):
            try:
                cnt = conn.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
                print(f"  - {t}: {cnt} rows")
            except Exception as e:
                print(f"  - {t}: error ({e})")
        conn.close()


if __name__ == "__main__":
    migrate_all()
