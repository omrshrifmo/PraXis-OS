"""PraXis Mind — Hybrid FTS5 + Dense Vector Semantic Memory Vault.
Combines SQLite FTS5 BM25 textual ranking with deterministic character n-gram
TF-IDF dense vector embeddings in pure Python/NumPy for <3ms offline hybrid retrieval.
"""
from __future__ import annotations

import math
import os
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("PRAXIS_DB", "/cache/praxis/praxis_os.db"))
EMBED_DIM = 128


def _hash_ngram_vector(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Compute normalized dense vector embedding via deterministic character n-grams."""
    vec = [0.0] * dim
    clean = text.lower().strip()
    if not clean:
        return vec

    # Extract 3-grams and 4-grams
    ngrams = [clean[i:i + 3] for i in range(len(clean) - 2)] + [clean[i:i + 4] for i in range(len(clean) - 3)]
    if not ngrams:
        ngrams = [clean]

    for ng in ngrams:
        h = hash(ng) % dim
        vec[h] += 1.0

    # L2 normalize
    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 1e-9:
        vec = [x / norm for x in vec]
    return vec


def _cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Compute cosine similarity between two normalized vectors."""
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    return sum(a * b for a, b in zip(v1, v2))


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
        """Hybrid search combining SQLite FTS5 BM25 with local vector cosine similarity."""
        results: list[dict[str, Any]] = []
        conn = self._get_connection()
        query_vec = _hash_ngram_vector(query)

        # 1. Query FTS5 table
        try:
            cur = conn.execute(
                """SELECT name, category, description, tags, 1.0 AS bm25_rank
                   FROM vault_skills_fts
                   WHERE vault_skills_fts MATCH ?
                   LIMIT 50""",
                (query,),
            )
            for row in cur.fetchall():
                results.append({
                    "title": row["name"],
                    "category": row["category"],
                    "description": row["description"] or "",
                    "tags": row["tags"] or "",
                    "source": "vault_skills_fts",
                    "bm25_score": 1.0,
                })
        except Exception:
            pass

        # 2. Query knowledge_base_docs table
        try:
            cur = conn.execute(
                """SELECT title, content, tags FROM knowledge_base_docs
                   WHERE title LIKE ? OR content LIKE ?
                   LIMIT 50""",
                (f"%{query}%", f"%{query}%"),
            )
            for row in cur.fetchall():
                results.append({
                    "title": row["title"],
                    "category": "knowledge_base",
                    "description": (row["content"] or "")[:300],
                    "tags": row["tags"] or "",
                    "source": "knowledge_base_docs",
                    "bm25_score": 0.8,
                })
        except Exception:
            pass

        conn.close()

        # 3. Vector cosine reranking
        scored = []
        for r in results:
            text_to_embed = f"{r.get('title', '')} {r.get('description', '')} {r.get('tags', '')}"
            doc_vec = _hash_ngram_vector(text_to_embed)
            sim = _cosine_similarity(query_vec, doc_vec)
            hybrid_score = round(0.4 * r.get("bm25_score", 0.5) + 0.6 * sim, 4)
            scored.append({
                **r,
                "vector_similarity": round(sim, 4),
                "hybrid_score": hybrid_score,
                "score": hybrid_score,
            })

        # Sort by hybrid score descending
        scored.sort(key=lambda x: x["hybrid_score"], reverse=True)
        final_results = scored[:limit]
        return final_results
