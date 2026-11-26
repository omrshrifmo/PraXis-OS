"""XDG-compatible paths for PraXis OS, overridable via environment variables."""
from __future__ import annotations

import os
from pathlib import Path


def _xdg(env_var: str, default_subpath: str) -> Path:
    val = os.environ.get(env_var)
    return Path(val).expanduser() if val else Path.home() / default_subpath


PRAXIS_HOME = Path(
    os.environ.get("PRAXIS_HOME", str(Path(__file__).resolve().parents[2]))
)
PRAXIS_CONFIG_DIR = Path(
    os.environ.get("PRAXIS_CONFIG_DIR", str(_xdg("XDG_CONFIG_HOME", ".config") / "praxis"))
)
PRAXIS_DATA_DIR = Path(
    os.environ.get("PRAXIS_DATA_DIR", str(_xdg("XDG_DATA_HOME", ".local/share") / "praxis"))
)
PRAXIS_CACHE_DIR = Path(
    os.environ.get("PRAXIS_CACHE_DIR", str(_xdg("XDG_CACHE_HOME", ".cache") / "praxis"))
)
PRAXIS_STATE_DIR = Path(
    os.environ.get("PRAXIS_STATE_DIR", str(_xdg("XDG_STATE_HOME", ".local/state") / "praxis"))
)

_LEGACY_PRIMARY_DB = Path.home() / ".gemini/config/memory/praxis_os.db"


def resolve_primary_db() -> Path:
    """Resolve the primary SQLite database path, preserving legacy DB if present."""
    env_db = os.environ.get("PRAXIS_DB_PATH")
    if env_db:
        return Path(env_db).expanduser()
    if _LEGACY_PRIMARY_DB.exists():
        return _LEGACY_PRIMARY_DB
    return PRAXIS_DATA_DIR / "praxis_os.db"


PRIMARY_DB = resolve_primary_db()
CACHE_DB = Path(os.environ.get("PRAXIS_CACHE_DB", str(PRAXIS_CACHE_DIR / "praxis_os.db")))
WORKSPACES_DIR = PRAXIS_CACHE_DIR / "workspaces"
WORKTREES_DIR = PRAXIS_CACHE_DIR / "worktrees"
TLS_DIR = PRAXIS_CACHE_DIR / "tls"
APK_DIR = PRAXIS_CACHE_DIR / "apk"
ATTESTATIONS_DIR = PRAXIS_CACHE_DIR / "attestations"
BACKUPS_DIR = PRAXIS_CACHE_DIR / "backups"
CHECKPOINTS_DIR = PRAXIS_CACHE_DIR / "checkpoints"
SCCACHE_DIR = PRAXIS_CACHE_DIR / "sccache"
ZIG_CACHE_DIR = PRAXIS_CACHE_DIR / "zig-cache"
SESSION_TOKEN_PATH = PRAXIS_CONFIG_DIR / "session.token"
GOAL_STATE_CACHE_PATH = PRAXIS_CACHE_DIR / "current_goal_state.json"
