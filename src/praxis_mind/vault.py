"""PraXis Mind — Vault & Knowledge Retrieval Layer."""
from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("PRAXIS_DB", "/cache/praxis/praxis_os.db"))
LEGACY_CACHE = Path.home() / ".gemini/config/memory/semantic_cache.db"


class KnowledgeVault:
    """Hybrid FTS5 and semantic retrieval engine."""

    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path or DB_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def search_skills(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search skills across local FTS5 database and legacy semantic cache."""
        results = []
        conn = self._get_connection()
        try:
            # First search local knowledge_base_docs with FTS5
            cur = conn.execute(
                "SELECT id, title, content, tags FROM knowledge_base_docs "
                "WHERE id IN (SELECT rowid FROM fts_knowledge WHERE fts_knowledge MATCH ?) "
                "LIMIT ?",
                (query, limit),
            )
            for row in cur.fetchall():
                results.append({
                    "id": row["id"],
                    "title": row["title"],
                    "content": row["content"][:300],
                    "tags": row["tags"],
                    "source": "knowledge_base",
                    "score": 0.95,
                })
        except Exception:
            # Fallback to LIKE
            cur = conn.execute(
                "SELECT id, title, content, tags FROM knowledge_base_docs "
                "WHERE title LIKE ? OR content LIKE ? LIMIT ?",
                (f"%{query}%", f"%{query}%", limit),
            )
            for row in cur.fetchall():
                results.append({
                    "id": row["id"],
                    "title": row["title"],
                    "content": row["content"][:300],
                    "tags": row["tags"],
                    "source": "knowledge_base_fallback",
                    "score": 0.80,
                })
        finally:
            conn.close()

        # Check legacy semantic_cache.db if results are few
        if len(results) < limit and LEGACY_CACHE.exists():
            try:
                lconn = sqlite3.connect(str(LEGACY_CACHE))
                lconn.row_factory = sqlite3.Row
                cur = lconn.execute(
                    "SELECT * FROM semantic_cache WHERE query LIKE ? OR response LIKE ? LIMIT ?",
                    (f"%{query}%", f"%{query}%", limit - len(results)),
                )
                for row in cur.fetchall():
                    results.append({
                        "id": dict(row).get("id", "legacy"),
                        "title": dict(row).get("query", "Cache Entry")[:60],
                        "content": dict(row).get("response", "")[:300],
                        "tags": "legacy",
                        "source": "semantic_cache",
                        "score": 0.75,
                    })
                lconn.close()
            except Exception:
                pass

        return results[:limit]

    def add_document(self, title: str, content: str, tags: list[str] | None = None) -> int:
        """Store a document into knowledge_base_docs and index it."""
        import json
        conn = self._get_connection()
        cur = conn.cursor()
        tags_json = json.dumps(tags or [])
        cur.execute(
            "INSERT INTO knowledge_base_docs (title, content, tags, fts_indexed, created_at) "
            "VALUES (?, ?, ?, 1, ?)",
            (title, content, tags_json, time.time()),
        )
        doc_id = cur.lastrowid
        try:
            conn.execute(
                "INSERT INTO fts_knowledge (rowid, title, content, tags) VALUES (?, ?, ?, ?)",
                (doc_id, title, content, tags_json),
            )
        except Exception:
            pass
        conn.commit()
        conn.close()
        return doc_id or 0
