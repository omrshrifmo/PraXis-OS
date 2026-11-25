"""OS Keyring & Encrypted Local Secrets Vault for PraXis OS v5.0.

Stores sensitive OAuth tokens and API keys in the native OS keyring when available,
falling back cleanly to an AES-128-CBC/HMAC (Fernet) encrypted file in
`~/.config/praxis-os/secrets.enc` with `0600` permissions — never plaintext in SQLite or git.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import platform
from pathlib import Path
from typing import Any

SERVICE_NAME = "praxis-os"


def _secrets_dir() -> Path:
    custom = os.environ.get("PRAXIS_SECRETS_DIR", "").strip()
    base = Path(custom) if custom else Path.home() / ".config" / "praxis-os"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _fernet_key() -> bytes:
    key_file = _secrets_dir() / ".master.key"
    if key_file.exists():
        raw = key_file.read_bytes().strip()
        if len(raw) == 44:
            return raw
    # Derive deterministic machine-bound seed if generating fresh key file
    seed = f"{platform.node()}:{os.getuid() if hasattr(os, 'getuid') else 'win'}:{os.urandom(16).hex()}"
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    key = base64.urlsafe_b64encode(digest)
    key_file.write_bytes(key)
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return key


def _enc_path() -> Path:
    return _secrets_dir() / "secrets.enc"


def _read_enc_store() -> dict[str, str]:
    p = _enc_path()
    if not p.exists():
        return {}
    try:
        from cryptography.fernet import Fernet

        f = Fernet(_fernet_key())
        plain = f.decrypt(p.read_bytes())
        data = json.loads(plain.decode("utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_enc_store(data: dict[str, str]) -> None:
    from cryptography.fernet import Fernet

    p = _enc_path()
    f = Fernet(_fernet_key())
    token = f.encrypt(json.dumps(data, sort_keys=True).encode("utf-8"))
    p.write_bytes(token)
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def get_secret(key: str, default: str = "") -> str:
    """Retrieve secret from OS keyring first, then encrypted local vault."""
    try:
        import keyring  # type: ignore[import-not-found]

        val = keyring.get_password(SERVICE_NAME, key)
        if val:
            return str(val)
    except Exception:
        pass
    store = _read_enc_store()
    return str(store.get(key) or default)


def set_secret(key: str, value: str) -> dict[str, Any]:
    """Store secret in OS keyring if available, and mirror into encrypted vault."""
    backend = "encrypted_file"
    try:
        import keyring  # type: ignore[import-not-found]

        keyring.set_password(SERVICE_NAME, key, value)
        backend = "os_keyring"
    except Exception:
        pass
    store = _read_enc_store()
    store[key] = value
    _write_enc_store(store)
    return {"ok": True, "key": key, "backend": backend, "stored": True}


def delete_secret(key: str) -> dict[str, Any]:
    """Remove secret from both OS keyring and encrypted local vault."""
    try:
        import keyring  # type: ignore[import-not-found]

        keyring.delete_password(SERVICE_NAME, key)
    except Exception:
        pass
    store = _read_enc_store()
    existed = key in store
    if existed:
        store.pop(key, None)
        _write_enc_store(store)
    return {"ok": True, "key": key, "deleted": existed}


def list_secret_keys() -> list[str]:
    """Return sorted key names stored in the encrypted vault (never values)."""
    return sorted(_read_enc_store().keys())
