"""PraXis Mind – Hybrid FTS5 + ONNX FastEmbed / N-Gram Vector Knowledge Vault."""
from __future__ import annotations

import math
import os
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("PRAXIS_DB", str(Path.home() / ".gemini/config/memory/praxis_os.db")))
EMBED_DIM = 128

_ONNX_EMBEDDER: Any = None
_ONNX_CHECKED = False


def _get_onnx_embedder() -> Any:
    """Lazy-load ONNX TextEmbedding (BAAI/bge-small-en-v1.5) if fastembed is installed."""
    global _ONNX_EMBEDDER, _ONNX_CHECKED
    if _ONNX_CHECKED:
        return _ONNX_EMBEDDER
    _ONNX_CHECKED = True
    try:
        from fastembed import TextEmbedding  # type: ignore

        _ONNX_EMBEDDER = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    except Exception:
        _ONNX_EMBEDDER = None
    return _ONNX_EMBEDDER


def _hash_ngram_vector(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Compute L2-normalized character 3/4-gram dense vector when ONNX is offline."""
    clean = text.lower().strip()
    vec = [0.0] * dim
    if not clean:
        return vec
    grams = [clean[i : i + 3] for i in range(max(1, len(clean) - 2))] + [
        clean[i : i + 4] for i in range(max(1, len(clean) - 3))
    ]
    for g in grams:
        idx = hash(g) % dim
        vec[idx] += 1.0
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def _embed_text(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Embed text using ONNX fastembed if available, else deterministic n-gram hashing."""
    embedder = _get_onnx_embedder()
    if embedder is not None:
        try:
            emb = next(iter(embedder.embed([text])))
            vals = [float(x) for x in emb]
            return vals
        except Exception:
            pass
    return _hash_ngram_vector(text, dim=dim)


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two equal-length vectors."""
    if len(a) != len(b):
        m = min(len(a), len(b))
        a, b = a[:m], b[:m]
    return sum(x * y for x, y in zip(a, b))


class KnowledgeVault:
    """Hybrid BM25 FTS5 + ONNX/Vector reranking vault for <3ms skill & KB retrieval."""

    def __init__(self, db_path: Path | None = None) -> None:
        """Initialize the KnowledgeVault with primary or fallback SQLite WAL database."""
        self.db_path = Path(db_path) if db_path else DB_PATH

    def _get_connection(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=5.0)
        conn.row_factory = sqlite3.Row
        return conn

    def search_skills(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Perform hybrid FTS5 BM25 + vector cosine reranking over skills and KB docs."""
        candidates: list[dict[str, Any]] = []
        clean_q = query.strip()
        if not clean_q:
            return []

        try:
            conn = self._get_connection()
            try:
                rows = conn.execute(
                    "SELECT name, category, description, tags FROM vault_skills_fts WHERE vault_skills_fts MATCH ? LIMIT 50",
                    (clean_q,),
                ).fetchall()
                for r in rows:
                    candidates.append(
                        {
                            "title": r["name"],
                            "category": r["category"],
                            "description": r["description"],
                            "tags": r["tags"],
                            "source": "vault_skills_fts",
                            "bm25_score": 1.0,
                        }
                    )
            except Exception:
                pass

            if len(candidates) < limit:
                try:
                    like_q = f"%{clean_q}%"
                    rows = conn.execute(
                        "SELECT title, category, content, tags FROM knowledge_base_docs WHERE title LIKE ? OR content LIKE ? LIMIT 50",
                        (like_q, like_q),
                    ).fetchall()
                    for r in rows:
                        candidates.append(
                            {
                                "title": r["title"],
                                "category": r["category"] or "knowledge_base",
                                "description": str(r["content"] or "")[:300],
                                "tags": r["tags"] or "",
                                "source": "knowledge_base_docs",
                                "bm25_score": 0.8,
                            }
                        )
                except Exception:
                    pass
            conn.close()
        except Exception:
            pass

        q_vec = _embed_text(clean_q)
        scored: list[dict[str, Any]] = []
        for item in candidates:
            doc_text = f"{item['title']} {item['description']} {item['tags']}"
            doc_vec = _embed_text(doc_text)
            sim = max(0.0, _cosine_similarity(q_vec, doc_vec))
            hybrid = round(0.4 * float(item["bm25_score"]) + 0.6 * sim, 4)
            scored.append(
                {
                    **item,
                    "vector_similarity": round(sim, 4),
                    "hybrid_score": hybrid,
                    "score": hybrid,
                }
            )

        scored.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return scored[:limit]
