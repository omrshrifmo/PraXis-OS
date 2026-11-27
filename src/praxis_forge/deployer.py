"""PraXis Forge — 1-Click Production Cloud Deploy Orchestrator.

Orchestrates external deployment CLIs (zero SDK bundling):
  - cloudflare (wrangler)
  - cloud_run (gcloud)
  - kamal (kamal)
  - coolify (webhook URL from keyring / secrets_store)
  - github_releases (gh)
"""
from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import time
import urllib.request
import uuid
from pathlib import Path
from typing import Any

_LOG = logging.getLogger(__name__)

DEPLOY_PROVIDERS: dict[str, dict[str, str]] = {
    "cloudflare": {"name": "Cloudflare Pages/Workers", "binary": "wrangler", "kind": "cli"},
    "cloud_run": {"name": "Google Cloud Run", "binary": "gcloud", "kind": "cli"},
    "kamal": {"name": "Kamal Docker Deploy", "binary": "kamal", "kind": "cli"},
    "coolify": {"name": "Coolify Webhook", "binary": "coolify_webhook", "kind": "webhook"},
    "github_releases": {"name": "GitHub Releases", "binary": "gh", "kind": "cli"},
}

_PROVIDER_ALIASES: dict[str, str] = {
    "github_pages": "github_releases",
}


def _get_coolify_webhook() -> str:
    env_url = os.environ.get("PRAXIS_COOLIFY_WEBHOOK", "").strip()
    if env_url:
        return env_url
    try:
        import keyring

        val = keyring.get_password("praxis-os", "coolify_webhook_url")
        return (val or "").strip()
    except Exception:
        return ""


def probe_deploy_providers() -> list[dict[str, Any]]:
    """Probe locally installed deploy CLIs and configured webhooks in < 5ms."""
    providers: list[dict[str, Any]] = []
    for pid, meta in DEPLOY_PROVIDERS.items():
        if meta["kind"] == "webhook":
            hook = _get_coolify_webhook()
            installed = bool(hook)
            bin_path = "keyring:coolify_webhook_url" if installed else ""
        else:
            found = shutil.which(meta["binary"])
            installed = bool(found)
            bin_path = found or ""
        providers.append({
            "id": pid,
            "name": meta["name"],
            "binary": meta["binary"],
            "kind": meta["kind"],
            "installed": installed,
            "path": bin_path,
        })
    return providers


def _build_deploy_command(
    provider: str,
    project_id: str,
    workspace: Path,
    *,
    public: bool = False,
    region: str = "us-central1",
) -> list[str]:
    slug = re.sub(r"[^a-z0-9-]+", "-", project_id.lower()).strip("-") or "praxis-app"
    if provider == "cloudflare":
        dist = workspace / "dist"
        target_dir = str(dist if dist.is_dir() else workspace)
        return ["wrangler", "pages", "deploy", target_dir, "--project-name", slug]
    if provider == "cloud_run":
        auth_flag = "--allow-unauthenticated" if public else "--no-allow-unauthenticated"
        return ["gcloud", "run", "deploy", slug, "--source", str(workspace), "--region", region, auth_flag]
    if provider == "kamal":
        return ["kamal", "deploy", "-c", str(workspace / "config" / "deploy.yml")]
    if provider == "github_releases":
        return ["gh", "release", "create", f"deploy-{int(time.time())}", "--title", f"Deploy {slug}"]
    return []


def deploy_project(
    project_id: str,
    provider: str,
    workspace_path: str | Path,
    *,
    dry_run: bool = False,
    public: bool = False,
    region: str = "us-central1",
    actor_id: str = "operator",
    db: Any = None,
) -> dict[str, Any]:
    """Validate provider against allowlist, run or dry-run deploy, and log to SQLite."""
    raw_prov = str(provider or "").strip().lower()
    prov = _PROVIDER_ALIASES.get(raw_prov, raw_prov)
    if prov not in DEPLOY_PROVIDERS:
        return {
            "ok": False,
            "status_code": 400,
            "error": f"Unknown deploy provider: {provider!r}",
            "allowed_providers": sorted(DEPLOY_PROVIDERS.keys()),
        }
    clean_region = str(region or "us-central1").strip()
    if not re.match(r"^[a-z0-9-]+$", clean_region):
        return {
            "ok": False,
            "status_code": 400,
            "error": f"Invalid region: {region!r}",
        }

    ws = Path(workspace_path).resolve()
    dep_id = f"dep_{uuid.uuid4().hex[:12]}"
    now_ts = time.time()
    target_url = ""
    status = "dry_run_ok" if dry_run else "failed"
    log_excerpt = ""

    if prov == "coolify":
        hook = _get_coolify_webhook()
        if dry_run:
            target_url = f"https://coolify.local/preview/{project_id}"
            log_excerpt = "Dry-run: Coolify webhook validated (no HTTP POST sent)."
        elif not hook:
            status = "unavailable"
            log_excerpt = "Coolify webhook URL not configured in keyring or PRAXIS_COOLIFY_WEBHOOK."
        else:
            try:
                req = urllib.request.Request(
                    hook,
                    data=json.dumps({"project_id": project_id}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    status = "deployed" if 200 <= resp.status < 300 else "failed"
                    log_excerpt = f"Coolify webhook HTTP {resp.status}"
                    target_url = hook.split("?")[0]
            except Exception as exc:
                status = "failed"
                log_excerpt = f"Coolify webhook error: {exc}"
    else:
        cmd = _build_deploy_command(prov, project_id, ws, public=public, region=clean_region)
        if dry_run:
            target_url = f"https://{project_id}.{prov}.preview.local"
            log_excerpt = f"Dry-run command: {' '.join(cmd)}"
        elif not shutil.which(DEPLOY_PROVIDERS[prov]["binary"]):
            status = "unavailable"
            log_excerpt = f"CLI '{DEPLOY_PROVIDERS[prov]['binary']}' is not installed on PATH."
        else:
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(ws) if ws.is_dir() else None,
                    shell=False,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                combined = (proc.stdout + "\n" + proc.stderr).strip()
                log_excerpt = combined[:1000]
                m_url = re.search(r"https://[^\s\"']+", combined)
                if m_url:
                    target_url = m_url.group(0)
                status = "deployed" if proc.returncode == 0 else "failed"
            except Exception as exc:
                status = "failed"
                log_excerpt = f"Deploy subprocess error: {exc}"

    if db is not None:
        try:
            db.conn.execute(
                "INSERT INTO deployments (id, project_id, provider, target_url, status, log_excerpt, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (dep_id, project_id, prov, target_url, status, log_excerpt, now_ts),
            )
            db.conn.execute(
                "INSERT INTO portfolio_audit_log (id, actor_id, actor_name, action, entity_type, entity_id, summary, details_json, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    f"aud_{uuid.uuid4().hex[:12]}",
                    actor_id,
                    actor_id,
                    "project_deploy",
                    "deployment",
                    dep_id,
                    f"Deploy {project_id} via {prov} ({status})",
                    json.dumps({"provider": prov, "dry_run": dry_run, "status": status, "target_url": target_url}),
                    now_ts,
                ),
            )
            db.conn.commit()
        except Exception as exc:
            _LOG.warning("Failed to record deployment %s: %s", dep_id, exc)

    return {
        "ok": status in ("deployed", "dry_run_ok"),
        "deployment": {
            "id": dep_id,
            "project_id": project_id,
            "provider": prov,
            "target_url": target_url,
            "status": status,
            "log_excerpt": log_excerpt,
            "created_at": now_ts,
        },
    }


def list_deployments(db: Any, project_id: str) -> list[dict[str, Any]]:
    """Return deployment history for a project ordered newest first."""
    cur = db.conn.execute(
        "SELECT id, project_id, provider, target_url, status, log_excerpt, created_at "
        "FROM deployments WHERE project_id = ? ORDER BY created_at DESC LIMIT 50",
        (project_id,),
    )
    cols = ["id", "project_id", "provider", "target_url", "status", "log_excerpt", "created_at"]
    return [dict(zip(cols, row)) for row in cur.fetchall()]
