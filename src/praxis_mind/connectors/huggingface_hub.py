"""First-Class Hugging Face Native Connector for PraXis OS v5.0.

Supports:
- Hugging Face token stored in OS keyring + reuse of `~/.cache/huggingface/token` / `HF_TOKEN`
- Hardware-aware model search & recommender (flags GGUF/ONNX models that fit `<= 8 GB` RAM PCs)
- Direct model pull into Ollama (`hf.co/<model_id>`) or local cache
- Hugging Face Serverless / Inference Providers bridge for BifrostRouter Tier 1
- Datasets listing & 1-click Hugging Face Spaces creation/deployment.
"""

from __future__ import annotations

import importlib
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import httpx


def _secrets() -> Any:
    return importlib.import_module("praxis_os.secrets_store")


def _hw() -> Any:
    return importlib.import_module("praxis_os.hardware_profile")

HF_API = "https://huggingface.co/api"
HF_ROUTER = "https://router.huggingface.co/v1/chat/completions"
SECRET_KEY = "huggingface_token"


def resolve_hf_token() -> tuple[str, str]:
    tok = _secrets().get_secret(SECRET_KEY)
    if tok:
        return tok, "os_keyring"
    cache_tok = Path.home() / ".cache" / "huggingface" / "token"
    if cache_tok.exists():
        val = cache_tok.read_text(encoding="utf-8", errors="ignore").strip()
        if val:
            return val, "hf_cache"
    env_tok = os.environ.get("HF_TOKEN", "").strip() or os.environ.get("HUGGING_FACE_HUB_TOKEN", "").strip()
    if env_tok:
        return env_tok, "env"
    return "", "none"


def _headers(token: str) -> dict[str, str]:
    h = {"User-Agent": "PraXis-OS/5.0.0"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _dir_size_mb(path: Path) -> float:
    if not path.exists():
        return 0.0
    total = 0
    for p in path.rglob("*"):
        if p.is_file():
            try:
                total += p.stat().st_size
            except OSError:
                pass
    return round(total / (1024 * 1024), 2)


def get_hf_status() -> dict[str, Any]:
    token, source = resolve_hf_token()
    hw = _hw().detect_hardware()
    cache_dir = Path.home() / ".cache" / "huggingface" / "hub"
    base = {
        "authenticated": False,
        "source": source,
        "user": None,
        "cache_size_mb": _dir_size_mb(cache_dir),
        "free_disk_gb": hw["free_disk_gb"],
        "ram_total_gb": hw["ram_total_gb"],
    }
    if not token:
        return base
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(f"{HF_API}/whoami-v2", headers=_headers(token))
            if resp.status_code != 200:
                base["error"] = f"Hugging Face HTTP {resp.status_code}"
                return base
            data = resp.json()
            base["authenticated"] = True
            base["user"] = {"name": data.get("name"), "fullname": data.get("fullname"), "type": data.get("type")}
            return base
    except Exception as exc:
        base["error"] = str(exc)
        return base


def save_hf_token(token: str) -> dict[str, Any]:
    clean = token.strip()
    if not clean:
        return {"ok": False, "error": "Empty Hugging Face token"}
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(f"{HF_API}/whoami-v2", headers=_headers(clean))
            if resp.status_code != 200:
                return {"ok": False, "error": f"Token rejected by Hugging Face (HTTP {resp.status_code})"}
            user = resp.json()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    stored = _secrets().set_secret(SECRET_KEY, clean)
    return {"ok": True, "name": user.get("name"), "backend": stored["backend"]}


def disconnect_hf() -> dict[str, Any]:
    return _secrets().delete_secret(SECRET_KEY)


def _estimate_model_ram_gb(model_id: str, tags: list[str]) -> float:
    low = model_id.lower()
    m = re.search(r"(\d+(?:\.\d+)?)b\b", low)
    params_b = float(m.group(1)) if m else 3.0
    is_quant = "gguf" in low or "gguf" in tags or "q4" in low or "onnx" in low or "onnx" in tags
    gb = params_b * (0.65 if is_quant else 2.1)
    return round(max(0.4, gb), 2)


def search_models(query: str = "qwen2.5-coder", max_ram_gb: float = 0.0, limit: int = 16) -> dict[str, Any]:
    """Search Hugging Face Hub and annotate hardware fit for old/low-spec PCs."""
    hw = _hw().detect_hardware()
    budget_gb = max_ram_gb if max_ram_gb > 0 else max(2.0, hw["ram_total_gb"] * 0.55)
    token, _ = resolve_hf_token()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                f"{HF_API}/models",
                headers=_headers(token),
                params={"search": query.strip() or "gguf", "sort": "downloads", "direction": -1, "limit": min(limit, 30)},
            )
            if resp.status_code != 200:
                return {"ok": False, "error": f"HF HTTP {resp.status_code}", "models": []}
            out = []
            for item in resp.json():
                mid = str(item.get("id") or "")
                tags = [str(t).lower() for t in (item.get("tags") or [])]
                est_ram = _estimate_model_ram_gb(mid, tags)
                fits = est_ram <= budget_gb
                out.append(
                    {
                        "id": mid,
                        "downloads": int(item.get("downloads") or 0),
                        "likes": int(item.get("likes") or 0),
                        "pipeline_tag": item.get("pipeline_tag") or "text-generation",
                        "is_gguf": "gguf" in mid.lower() or "gguf" in tags,
                        "is_onnx": "onnx" in mid.lower() or "onnx" in tags,
                        "est_ram_gb": est_ram,
                        "fits_hardware": fits,
                        "recommendation": "Fits local RAM" if fits else f"Use HF Serverless ({est_ram} GB > {budget_gb:.1f} GB budget)",
                    }
                )
            return {"ok": True, "budget_gb": round(budget_gb, 2), "models": out}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "models": []}


def pull_model(model_id: str) -> dict[str, Any]:
    """Pull a Hugging Face GGUF model via Ollama (`hf.co/<model_id>`) or record cached config."""
    clean = model_id.strip()
    if not clean:
        return {"ok": False, "error": "model_id required"}
    if shutil.which("ollama") and "gguf" in clean.lower():
        try:
            proc = subprocess.run(
                ["ollama", "pull", f"hf.co/{clean}"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode == 0:
                return {"ok": True, "model_id": clean, "backend": "ollama", "output": proc.stdout.strip()[:300]}
        except Exception:
            pass
    # Fallback: fetch model config/card into local cache cleanly
    token, _ = resolve_hf_token()
    target = Path.home() / ".cache" / "praxis" / "hf_models" / clean.replace("/", "__")
    target.mkdir(parents=True, exist_ok=True)
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(f"{HF_API}/models/{clean}", headers=_headers(token))
            if resp.status_code != 200:
                return {"ok": False, "error": f"HF HTTP {resp.status_code}"}
            (target / "model_info.json").write_text(resp.text, encoding="utf-8")
        return {"ok": True, "model_id": clean, "backend": "hf_cache", "path": str(target)}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def test_hf_inference(model_id: str = "Qwen/Qwen2.5-Coder-7B-Instruct", prompt: str = "Reply OK") -> dict[str, Any]:
    """Test Hugging Face Serverless Inference Router."""
    token, _ = resolve_hf_token()
    if not token:
        return {"ok": False, "error": "Hugging Face token required for Serverless Inference"}
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(
                HF_ROUTER,
                headers={**_headers(token), "Content-Type": "application/json"},
                json={
                    "model": model_id,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 64,
                },
            )
            if resp.status_code != 200:
                return {"ok": False, "status_code": resp.status_code, "error": resp.text[:300]}
            data = resp.json()
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            return {"ok": True, "model": model_id, "response": text}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_datasets(query: str = "code", limit: int = 12) -> dict[str, Any]:
    token, _ = resolve_hf_token()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                f"{HF_API}/datasets",
                headers=_headers(token),
                params={"search": query, "sort": "downloads", "direction": -1, "limit": min(limit, 25)},
            )
            if resp.status_code != 200:
                return {"ok": False, "datasets": [], "error": f"HF HTTP {resp.status_code}"}
            return {
                "ok": True,
                "datasets": [
                    {"id": d.get("id"), "downloads": int(d.get("downloads") or 0), "likes": int(d.get("likes") or 0)}
                    for d in resp.json()
                ],
            }
    except Exception as exc:
        return {"ok": False, "datasets": [], "error": str(exc)}


def list_spaces(author: str = "") -> dict[str, Any]:
    token, _ = resolve_hf_token()
    params: dict[str, Any] = {"sort": "likes", "direction": -1, "limit": 12}
    if author.strip():
        params["author"] = author.strip()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(f"{HF_API}/spaces", headers=_headers(token), params=params)
            if resp.status_code != 200:
                return {"ok": False, "spaces": [], "error": f"HF HTTP {resp.status_code}"}
            return {
                "ok": True,
                "spaces": [
                    {
                        "id": s.get("id"),
                        "sdk": s.get("sdk") or "static",
                        "likes": int(s.get("likes") or 0),
                        "url": f"https://huggingface.co/spaces/{s.get('id')}",
                    }
                    for s in resp.json()
                ],
            }
    except Exception as exc:
        return {"ok": False, "spaces": [], "error": str(exc)}


def deploy_space(space_name: str, sdk: str = "static", private: bool = False) -> dict[str, Any]:
    """Create or ensure a Hugging Face Space via Hub API."""
    token, _ = resolve_hf_token()
    if not token:
        return {"ok": False, "error": "Not authenticated with Hugging Face"}
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(
                f"{HF_API}/repos/create",
                headers={**_headers(token), "Content-Type": "application/json"},
                json={"type": "space", "name": space_name.strip(), "sdk": sdk, "private": bool(private)},
            )
            data = resp.json() if resp.content else {}
            if resp.status_code not in (200, 201, 409):
                return {"ok": False, "error": data.get("error") or f"HF HTTP {resp.status_code}"}
            url = data.get("url") or f"https://huggingface.co/spaces/{space_name.strip()}"
            return {"ok": True, "space_name": space_name.strip(), "sdk": sdk, "url": url}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
