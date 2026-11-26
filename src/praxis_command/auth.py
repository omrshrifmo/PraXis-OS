"""Authentication, session token, origin allowlist, and pairing rate-limiting for PraXis Command."""
from __future__ import annotations

import os
import secrets
import time
from http.cookies import SimpleCookie
from pathlib import Path

from praxis_os import paths

_ALLOWED_ORIGINS: frozenset[str] = frozenset({
    "http://127.0.0.1:8420",
    "http://localhost:8420",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "tauri://localhost",
    "http://tauri.localhost",
    "https://tauri.localhost",
})

_SESSION_TOKEN_CACHE: str | None = None
_PAIR_FAILURES: dict[str, list[float]] = {}
MAX_PAIR_ATTEMPTS = 5
PAIR_LOCKOUT_SECONDS = 300.0


def get_session_token_path() -> Path:
    """Return the path to session.token, respecting PRAXIS_CONFIG_DIR dynamically."""
    cfg_dir = os.environ.get("PRAXIS_CONFIG_DIR")
    if cfg_dir:
        return Path(cfg_dir).expanduser() / "session.token"
    return paths.SESSION_TOKEN_PATH


def get_or_create_session_token(force_reload: bool = False) -> str:
    """Return deterministic env token or generate/persist a 256-bit token with 0600 permissions."""
    global _SESSION_TOKEN_CACHE
    env_tok = os.environ.get("PRAXIS_SESSION_TOKEN", "").strip()
    if env_tok:
        return env_tok
    if _SESSION_TOKEN_CACHE and not force_reload:
        return _SESSION_TOKEN_CACHE

    tok_path = get_session_token_path()
    tok_path.parent.mkdir(parents=True, exist_ok=True)
    if tok_path.exists():
        existing = tok_path.read_text(encoding="utf-8").strip()
        if existing:
            try:
                tok_path.chmod(0o600)
            except OSError:
                pass
            _SESSION_TOKEN_CACHE = existing
            return existing

    token = secrets.token_urlsafe(32)
    tok_path.write_text(token + "\n", encoding="utf-8")
    try:
        tok_path.chmod(0o600)
    except OSError:
        pass
    _SESSION_TOKEN_CACHE = token
    return token


def extract_request_token(headers: dict[str, str] | object) -> str:
    """Extract bearer, X-Praxis-Token, or HttpOnly cookie token from request headers."""
    get_hdr = getattr(headers, "get", None)
    if get_hdr is None:
        return ""
    auth_hdr = (get_hdr("Authorization") or "").strip()
    if auth_hdr.lower().startswith("bearer "):
        return auth_hdr[7:].strip()
    x_tok = (get_hdr("X-Praxis-Token") or "").strip()
    if x_tok:
        return x_tok
    cookie_hdr = get_hdr("Cookie") or ""
    if cookie_hdr:
        c = SimpleCookie()
        try:
            c.load(cookie_hdr)
            if "praxis_session" in c:
                return c["praxis_session"].value.strip()
        except Exception:
            pass
    return ""


def is_authenticated(headers: dict[str, str] | object) -> bool:
    """Constant-time check of request token against active session token."""
    provided = extract_request_token(headers)
    if not provided:
        return False
    expected = get_or_create_session_token()
    return secrets.compare_digest(provided, expected)


def is_allowed_origin(origin: str | None) -> bool:
    """Strict origin allowlist check (blocks wildcard *)."""
    if not origin:
        return False
    norm = origin.strip().rstrip("/")
    if norm in _ALLOWED_ORIGINS:
        return True
    extra = os.environ.get("PRAXIS_ALLOWED_ORIGINS", "")
    tailscale = os.environ.get("PRAXIS_TAILSCALE_ORIGIN", "")
    allowed_extra = {
        o.strip().rstrip("/")
        for o in (extra.split(",") + [tailscale])
        if o.strip()
    }
    return norm in allowed_extra


def check_pair_rate_limit(client_key: str) -> bool:
    """Return True if client_key is allowed to attempt pairing, False if locked out (429)."""
    now = time.time()
    attempts = [t for t in _PAIR_FAILURES.get(client_key, []) if now - t < PAIR_LOCKOUT_SECONDS]
    _PAIR_FAILURES[client_key] = attempts
    return len(attempts) < MAX_PAIR_ATTEMPTS


def record_pair_failure(client_key: str) -> None:
    now = time.time()
    attempts = [t for t in _PAIR_FAILURES.get(client_key, []) if now - t < PAIR_LOCKOUT_SECONDS]
    attempts.append(now)
    _PAIR_FAILURES[client_key] = attempts


def clear_pair_failures(client_key: str) -> None:
    _PAIR_FAILURES.pop(client_key, None)


def reset_rate_limiter_for_tests() -> None:
    _PAIR_FAILURES.clear()
