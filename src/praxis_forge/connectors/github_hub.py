"""First-Class GitHub Native Connector for PraXis OS v5.0.

Supports:
- GitHub OAuth Device Flow (zero manual PAT copy-paste)
- Automatic reuse of `gh auth token` CLI session or OS keyring token
- Real repo listing, creation, cloning into ~/PraXisProjects/<repo>
- Real Issues, Pull Requests, GitHub Actions workflow runs + failed log inspection,
  and GitHub Release creation.
"""

from __future__ import annotations

import importlib
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import httpx


def _secrets() -> Any:
    return importlib.import_module("praxis_os.secrets_store")

GITHUB_API = "https://api.github.com"
DEFAULT_CLIENT_ID = os.environ.get("PRAXIS_GITHUB_CLIENT_ID", "178c6fc778ccc68e1d6a")
SECRET_KEY = "github_oauth_token"


def resolve_github_token() -> tuple[str, str]:
    """Resolve token from OS keyring, `gh auth token`, or GITHUB_TOKEN env."""
    tok = _secrets().get_secret(SECRET_KEY)
    if tok:
        return tok, "os_keyring"
    if shutil.which("gh"):
        try:
            out = subprocess.check_output(["gh", "auth", "token"], text=True, timeout=2.0, stderr=subprocess.DEVNULL).strip()
            if out:
                return out, "gh_cli"
        except Exception:
            pass
    env_tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if env_tok:
        return env_tok, "env"
    return "", "none"


def _headers(token: str) -> dict[str, str]:
    h = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "PraXis-OS/5.0.0",
    }
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def get_github_status() -> dict[str, Any]:
    """Return authenticated user, token source, rate limit, and gh / gh aw CLI availability."""
    token, source = resolve_github_token()
    gh_installed = bool(shutil.which("gh"))
    gh_aw_installed = False
    if gh_installed:
        try:
            exts = subprocess.check_output(["gh", "extension", "list"], text=True, timeout=2.0, stderr=subprocess.DEVNULL)
            gh_aw_installed = "gh-aw" in exts
        except Exception:
            pass

    if not token:
        return {
            "authenticated": False,
            "source": "none",
            "user": None,
            "gh_installed": gh_installed,
            "gh_aw_installed": gh_aw_installed,
            "rate_limit": None,
        }

    try:
        with httpx.Client(timeout=6.0) as client:
            u_resp = client.get(f"{GITHUB_API}/user", headers=_headers(token))
            if u_resp.status_code != 200:
                return {
                    "authenticated": False,
                    "source": source,
                    "error": f"GitHub HTTP {u_resp.status_code}",
                    "gh_installed": gh_installed,
                    "gh_aw_installed": gh_aw_installed,
                }
            user = u_resp.json()
            rl_resp = client.get(f"{GITHUB_API}/rate_limit", headers=_headers(token))
            rl = rl_resp.json().get("rate") if rl_resp.status_code == 200 else None
            return {
                "authenticated": True,
                "source": source,
                "user": {
                    "login": user.get("login"),
                    "name": user.get("name"),
                    "html_url": user.get("html_url"),
                    "public_repos": user.get("public_repos"),
                },
                "scopes": u_resp.headers.get("X-OAuth-Scopes", ""),
                "rate_limit": rl,
                "gh_installed": gh_installed,
                "gh_aw_installed": gh_aw_installed,
            }
    except Exception as exc:
        return {
            "authenticated": False,
            "source": source,
            "error": str(exc),
            "gh_installed": gh_installed,
            "gh_aw_installed": gh_aw_installed,
        }


def save_github_token(token: str) -> dict[str, Any]:
    """Validate a GitHub token against /user and store it in the OS keyring."""
    clean = token.strip()
    if not clean:
        return {"ok": False, "error": "Empty token"}
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(f"{GITHUB_API}/user", headers=_headers(clean))
            if resp.status_code != 200:
                return {"ok": False, "error": f"Token rejected by GitHub (HTTP {resp.status_code})"}
            user = resp.json()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    stored = _secrets().set_secret(SECRET_KEY, clean)
    return {"ok": True, "login": user.get("login"), "backend": stored["backend"]}


def disconnect_github() -> dict[str, Any]:
    """Remove stored GitHub token from OS keyring."""
    return _secrets().delete_secret(SECRET_KEY)


def start_device_flow(client_id: str = "") -> dict[str, Any]:
    """Initiate GitHub OAuth Device Flow (`POST https://github.com/login/device/code`)."""
    cid = (client_id or DEFAULT_CLIENT_ID).strip()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                "https://github.com/login/device/code",
                headers={"Accept": "application/json"},
                data={"client_id": cid, "scope": "repo workflow read:user"},
            )
            data = resp.json()
            if resp.status_code != 200 or "device_code" not in data:
                return {"ok": False, "error": data.get("error_description") or data.get("error") or "Device flow failed"}
            return {
                "ok": True,
                "client_id": cid,
                "device_code": data["device_code"],
                "user_code": data["user_code"],
                "verification_uri": data["verification_uri"],
                "expires_in": data.get("expires_in", 900),
                "interval": data.get("interval", 5),
            }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def poll_device_flow(device_code: str, client_id: str = "") -> dict[str, Any]:
    """Poll GitHub OAuth Device Flow token endpoint and persist in OS keyring on success."""
    cid = (client_id or DEFAULT_CLIENT_ID).strip()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": cid,
                    "device_code": device_code,
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                },
            )
            data = resp.json()
            if "access_token" in data:
                stored = _secrets().set_secret(SECRET_KEY, data["access_token"])
                return {"ok": True, "authenticated": True, "backend": stored["backend"]}
            return {
                "ok": False,
                "authenticated": False,
                "error": data.get("error", "authorization_pending"),
                "error_description": data.get("error_description", ""),
            }
    except Exception as exc:
        return {"ok": False, "authenticated": False, "error": str(exc)}


def list_repos(per_page: int = 30) -> dict[str, Any]:
    """List repositories for the authenticated GitHub user."""
    token, _ = resolve_github_token()
    if not token:
        return {"ok": False, "error": "Not authenticated with GitHub", "repos": []}
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                f"{GITHUB_API}/user/repos",
                headers=_headers(token),
                params={"sort": "updated", "per_page": min(per_page, 100)},
            )
            if resp.status_code != 200:
                return {"ok": False, "error": f"GitHub HTTP {resp.status_code}", "repos": []}
            repos = [
                {
                    "id": r.get("id"),
                    "name": r.get("name"),
                    "full_name": r.get("full_name"),
                    "private": bool(r.get("private")),
                    "html_url": r.get("html_url"),
                    "clone_url": r.get("clone_url"),
                    "default_branch": r.get("default_branch", "main"),
                    "language": r.get("language") or "",
                    "updated_at": r.get("updated_at"),
                }
                for r in resp.json()
            ]
            return {"ok": True, "repos": repos, "count": len(repos)}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "repos": []}


def create_repo(name: str, description: str = "", private: bool = True) -> dict[str, Any]:
    """Create a new GitHub repository for the authenticated user."""
    token, _ = resolve_github_token()
    if not token:
        return {"ok": False, "error": "Not authenticated with GitHub"}
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                f"{GITHUB_API}/user/repos",
                headers=_headers(token),
                json={"name": name.strip(), "description": description.strip(), "private": bool(private), "auto_init": True},
            )
            data = resp.json()
            if resp.status_code not in (200, 201):
                return {"ok": False, "error": data.get("message", f"HTTP {resp.status_code}")}
            return {
                "ok": True,
                "repo": {
                    "full_name": data.get("full_name"),
                    "html_url": data.get("html_url"),
                    "clone_url": data.get("clone_url"),
                    "default_branch": data.get("default_branch", "main"),
                },
            }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def clone_repo(repo_or_url: str, target_dir: str = "") -> dict[str, Any]:
    """Clone a GitHub repo into ~/PraXisProjects/<repo> cleanly using shell=False."""
    raw = repo_or_url.strip()
    if not raw:
        return {"ok": False, "error": "Repository name or URL is required"}
    url = raw if raw.startswith(("http://", "https://", "git@")) else f"https://github.com/{raw}.git"
    slug = url.rstrip("/").split("/")[-1].removesuffix(".git")
    dest = Path(target_dir).expanduser() if target_dir else (Path.home() / "PraXisProjects" / slug)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if (dest / ".git").exists():
        return {"ok": True, "path": str(dest), "status": "already_cloned"}
    try:
        proc = subprocess.run(
            ["git", "clone", "--depth", "1", url, str(dest)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            return {"ok": False, "error": (proc.stderr or proc.stdout).strip()[:400]}
        return {"ok": True, "path": str(dest), "status": "cloned"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_issues(owner: str, repo: str) -> dict[str, Any]:
    token, _ = resolve_github_token()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(f"{GITHUB_API}/repos/{owner}/{repo}/issues", headers=_headers(token), params={"per_page": 25})
            if resp.status_code != 200:
                return {"ok": False, "error": f"HTTP {resp.status_code}", "issues": []}
            items = [
                {"number": i["number"], "title": i["title"], "state": i["state"], "html_url": i["html_url"]}
                for i in resp.json()
                if "pull_request" not in i
            ]
            return {"ok": True, "issues": items}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "issues": []}


def list_pulls(owner: str, repo: str) -> dict[str, Any]:
    token, _ = resolve_github_token()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(f"{GITHUB_API}/repos/{owner}/{repo}/pulls", headers=_headers(token), params={"per_page": 25})
            if resp.status_code != 200:
                return {"ok": False, "error": f"HTTP {resp.status_code}", "pulls": []}
            items = [
                {"number": p["number"], "title": p["title"], "state": p["state"], "html_url": p["html_url"]}
                for p in resp.json()
            ]
            return {"ok": True, "pulls": items}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "pulls": []}


def create_pull(owner: str, repo: str, title: str, head: str, base: str = "main", body: str = "") -> dict[str, Any]:
    token, _ = resolve_github_token()
    if not token:
        return {"ok": False, "error": "Not authenticated with GitHub"}
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
                headers=_headers(token),
                json={"title": title, "head": head, "base": base, "body": body},
            )
            data = resp.json()
            if resp.status_code not in (200, 201):
                return {"ok": False, "error": data.get("message", f"HTTP {resp.status_code}")}
            return {"ok": True, "number": data.get("number"), "html_url": data.get("html_url")}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def list_actions(owner: str, repo: str) -> dict[str, Any]:
    token, _ = resolve_github_token()
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                f"{GITHUB_API}/repos/{owner}/{repo}/actions/runs",
                headers=_headers(token),
                params={"per_page": 15},
            )
            if resp.status_code != 200:
                return {"ok": False, "error": f"HTTP {resp.status_code}", "runs": []}
            runs = [
                {
                    "id": r["id"],
                    "name": r.get("name"),
                    "status": r.get("status"),
                    "conclusion": r.get("conclusion"),
                    "html_url": r.get("html_url"),
                    "head_branch": r.get("head_branch"),
                }
                for r in resp.json().get("workflow_runs", [])
            ]
            return {"ok": True, "runs": runs}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "runs": []}


def create_release(
    owner: str,
    repo: str,
    tag_name: str,
    name: str = "",
    body: str = "",
    draft: bool = False,
    prerelease: bool = False,
) -> dict[str, Any]:
    token, _ = resolve_github_token()
    if not token:
        return {"ok": False, "error": "Not authenticated with GitHub"}
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.post(
                f"{GITHUB_API}/repos/{owner}/{repo}/releases",
                headers=_headers(token),
                json={
                    "tag_name": tag_name,
                    "name": name or tag_name,
                    "body": body or f"Automated release {tag_name} by PraXis OS v5.0",
                    "draft": bool(draft),
                    "prerelease": bool(prerelease),
                },
            )
            data = resp.json()
            if resp.status_code not in (200, 201):
                return {"ok": False, "error": data.get("message", f"HTTP {resp.status_code}")}
            return {"ok": True, "release_id": data.get("id"), "html_url": data.get("html_url"), "tag_name": data.get("tag_name")}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
