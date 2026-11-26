"""Git Worktree Manager with file ownership locks (SQLite WAL)."""
import os
import sqlite3
import subprocess
import time
import uuid
from pathlib import Path

_CACHE_DIR = Path(os.environ.get('PRAXIS_CACHE_DIR', str(Path.home() / '.cache' / 'praxis')))
WORKTREE_BASE = _CACHE_DIR / 'worktrees'
DB_PATH = _CACHE_DIR / 'praxis_os.db'


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(DB_PATH), timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("""
        CREATE TABLE IF NOT EXISTS file_ownership_locks (
            lock_id TEXT PRIMARY KEY,
            agent_id TEXT NOT NULL,
            file_path TEXT NOT NULL,
            acquired_at REAL NOT NULL,
            released_at REAL,
            worktree TEXT
        )
    """)
    con.commit()
    return con


class WorktreeManager:
    """Manages git worktrees and file ownership locks for parallel agents."""

    def __init__(self, repo_root: str | None = None,
                 db_path: str = str(DB_PATH)):
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[2])
        self.db_path = Path(db_path)

    # ── Worktree operations ──────────────────────────────────────────────────

    def create_worktree(self, engine_name: str, branch_name: str) -> dict:
        """
        Create a git worktree for an engine.
        Returns {"path": str, "branch": str, "success": bool}.
        """
        worktree_path = WORKTREE_BASE / engine_name / branch_name
        worktree_path.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            ["git", "worktree", "add", "-b", branch_name, str(worktree_path)],
            cwd=str(self.repo_root), capture_output=True, text=True,
        )
        if result.returncode != 0:
            # Branch may already exist — try without -b
            result = subprocess.run(
                ["git", "worktree", "add", str(worktree_path), branch_name],
                cwd=str(self.repo_root), capture_output=True, text=True,
            )
        return {
            "success": result.returncode == 0,
            "path": str(worktree_path),
            "branch": branch_name,
            "error": result.stderr if result.returncode != 0 else None,
        }

    def remove_worktree(self, path: str) -> bool:
        result = subprocess.run(
            ["git", "worktree", "remove", "--force", path],
            cwd=str(self.repo_root), capture_output=True, text=True,
        )
        return result.returncode == 0

    def list_worktrees(self) -> list[dict]:
        result = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=str(self.repo_root), capture_output=True, text=True,
        )
        worktrees: list[dict] = []
        current: dict = {}
        for line in result.stdout.splitlines():
            if line.startswith("worktree "):
                if current:
                    worktrees.append(current)
                current = {"path": line.split(" ", 1)[1]}
            elif line.startswith("branch "):
                current["branch"] = line.split(" ", 1)[1]
            elif line.startswith("HEAD "):
                current["head"] = line.split(" ", 1)[1]
        if current:
            worktrees.append(current)
        return worktrees

    # ── File ownership locks ─────────────────────────────────────────────────

    def lock_files(self, agent_id: str, file_paths: list[str],
                   worktree: str | None = None) -> list[str]:
        """
        Acquire ownership locks on a list of file paths.
        Raises RuntimeError if any file is already locked by another agent.
        Returns list of lock_ids.
        """
        con = _connect()
        lock_ids: list[str] = []
        try:
            for fp in file_paths:
                # Check for existing live lock
                row = con.execute(
                    "SELECT agent_id FROM file_ownership_locks "
                    "WHERE file_path=? AND released_at IS NULL",
                    (fp,)
                ).fetchone()
                if row and row[0] != agent_id:
                    raise RuntimeError(
                        f"File {fp!r} is locked by agent {row[0]!r}"
                    )
                lock_id = str(uuid.uuid4())
                con.execute(
                    "INSERT OR REPLACE INTO file_ownership_locks "
                    "(lock_id, agent_id, file_path, acquired_at, worktree) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (lock_id, agent_id, fp, time.time(), worktree),
                )
                lock_ids.append(lock_id)
            con.commit()
        finally:
            con.close()
        return lock_ids

    def release_locks(self, lock_ids: list[str]) -> int:
        """Release ownership locks by lock_id. Returns count released."""
        con = _connect()
        try:
            cur = con.execute(
                f"UPDATE file_ownership_locks SET released_at=? "
                f"WHERE lock_id IN ({','.join('?' * len(lock_ids))})",
                [time.time()] + lock_ids,
            )
            con.commit()
            return cur.rowcount
        finally:
            con.close()

    def list_locks(self, active_only: bool = True) -> list[dict]:
        con = _connect()
        try:
            query = "SELECT lock_id, agent_id, file_path, acquired_at, worktree FROM file_ownership_locks"
            if active_only:
                query += " WHERE released_at IS NULL"
            rows = con.execute(query).fetchall()
            return [
                {"lock_id": r[0], "agent_id": r[1], "file_path": r[2],
                 "acquired_at": r[3], "worktree": r[4]}
                for r in rows
            ]
        finally:
            con.close()
