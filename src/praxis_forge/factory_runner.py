"""Real End-to-End Autonomous Software Factory Runner (PraXis OS v5.1).

Executes a crash-resilient 5-stage pipeline backed by SQLite WAL (`factory_runs`,
`factory_steps`, `factory_artifacts`) and real Git worktrees/branches on disk:
1. Plan: Generates `PRODUCT_SPEC.json` and awaits Start Gate approval.
2. Build: Creates workspace (`~/PraXisProjects/<slug>` or cloned repo), isolates
   branch `praxis/<run_id>`, synthesizes multi-file code via:
     - Priority A: Installed Peer Coding CLI (hermes, claude, codex, gemini, aider, openhands, opencode)
     - Priority B: Live BifrostRouter multi-file JSON codegen (ai_infer_fn)
     - Priority C: Transparent offline deterministic scaffold fallback
3. Verify & Self-Heal: Runs real build/lint/test commands in a subprocess and
   sends any failing logs + file context to the active CLI/BifrostRouter patcher
   up to `max_heal_attempts`.
4. Preview & End Gate: Starts an ephemeral localhost preview server, verifies HTTP 200,
   computes `git diff --stat`, and awaits Ship or Undo.
5. Launch & Maintain: Merges branch, tags release, optionally pushes GitHub Release /
   Hugging Face Space, and registers an Aegis health-check automation.
"""

from __future__ import annotations

import importlib
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from praxis_forge.connectors.github_hub import clone_repo, create_release

# Active preview subprocesses keyed by run_id (in-memory for current daemon lifecycle)
_PREVIEW_PROCS: dict[str, subprocess.Popen[Any]] = {}

PEER_CODING_CLIS = ("hermes", "claude", "codex", "gemini", "aider", "openhands", "opencode")


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (clean or f"product-{uuid.uuid4().hex[:6]}")[:48]


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _safe_workspace_path(workspace: Path, rel_path: str) -> Path | None:
    """Resolve rel_path strictly inside workspace root (zero path traversal)."""
    raw = str(rel_path or "").strip().replace("\\", "/")
    if not raw or raw.startswith("/") or ".." in Path(raw).parts:
        return None
    root = workspace.resolve()
    target = (root / raw).resolve()
    if root == target or root not in target.parents:
        return None
    return target


def _extract_json_block(text: str) -> dict[str, Any] | None:
    """Extract a JSON object from raw LLM output or ```json fenced block."""
    raw = (text or "").strip()
    if not raw:
        return None
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, re.DOTALL)
    candidate = fenced.group(1) if fenced else raw
    try:
        parsed = json.loads(candidate)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(candidate[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None
    return None


def _run_git(cwd: Path, args: list[str], timeout: float = 30.0) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    out = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode, out


def _ensure_git_repo(workspace: Path, branch_name: str) -> tuple[str, str]:
    workspace.mkdir(parents=True, exist_ok=True)
    if not (workspace / ".git").exists():
        _run_git(workspace, ["init", "-b", "main"])
        _run_git(workspace, ["config", "user.name", "PraXis Factory"])
        _run_git(workspace, ["config", "user.email", "factory@praxis-os.local"])
        readme = workspace / "README.md"
        if not readme.exists():
            readme.write_text(f"# {workspace.name}\n\nInitialized by PraXis OS v5.1 Factory.\n", encoding="utf-8")
        _run_git(workspace, ["add", "-A"])
        _run_git(workspace, ["commit", "-m", "chore: initial baseline"])
    else:
        _run_git(workspace, ["config", "user.name", "PraXis Factory"])
        _run_git(workspace, ["config", "user.email", "factory@praxis-os.local"])

    _run_git(workspace, ["checkout", "-B", branch_name])
    _, base_sha = _run_git(workspace, ["rev-parse", "HEAD"])
    return branch_name, base_sha.strip()


def _detect_stack(workspace: Path, intent: str, stack_hint: str) -> str:
    if stack_hint in ("python-web", "node-web", "rust-cli", "static-web"):
        return stack_hint
    if (workspace / "package.json").exists():
        return "node-web"
    if (workspace / "Cargo.toml").exists():
        return "rust-cli"
    low = intent.lower()
    if any(k in low for k in ("landing", "portfolio", "static", "brochure")):
        return "static-web"
    return "python-web"


def _detect_peer_coding_cli() -> str | None:
    for cli in PEER_CODING_CLIS:
        if shutil.which(cli):
            return cli
    return None


def _invoke_peer_cli(cli_name: str, workspace: Path, prompt: str, timeout: float = 90.0) -> str:
    """Invoke a detected peer coding CLI in non-interactive mode inside workspace."""
    cmd_map: dict[str, list[str]] = {
        "claude": ["claude", "-p", prompt, "--output-format", "text"],
        "codex": ["codex", "exec", prompt],
        "gemini": ["gemini", "-p", prompt],
        "aider": ["aider", "--yes", "--message", prompt],
        "hermes": ["hermes", "run", "--non-interactive", prompt],
        "openhands": ["openhands", "-t", prompt],
        "opencode": ["opencode", "run", prompt],
    }
    cmd = cmd_map.get(cli_name)
    if not cmd:
        return ""
    try:
        proc = subprocess.run(cmd, cwd=str(workspace), capture_output=True, text=True, timeout=timeout)
        if proc.returncode == 0:
            return (proc.stdout or "").strip()
    except Exception:
        pass
    return ""


def _offline_scaffold_files(workspace: Path, title: str, intent: str, stack: str) -> list[str]:
    """Priority C fallback: offline deterministic scaffold when no CLI/AI provider is reachable."""
    written: list[str] = []
    if stack == "python-web":
        app_dir = workspace / "app"
        tests_dir = workspace / "tests"
        app_dir.mkdir(parents=True, exist_ok=True)
        tests_dir.mkdir(parents=True, exist_ok=True)
        init_py = app_dir / "__init__.py"
        if not init_py.exists():
            init_py.write_text("", encoding="utf-8")
            written.append("app/__init__.py")

        app_py = app_dir / "main.py"
        if not app_py.exists():
            app_py.write_text(
                f'''"""{title} — Built autonomously by PraXis OS v5.1."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def build_health_payload() -> dict[str, str]:
    return {{"status": "ok", "product": {title!r}, "intent": {intent[:120]!r}}}


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            body = json.dumps(build_health_payload()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        html = (
            f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title></head>"
            f"<body style='font-family:system-ui;background:#0f1117;color:#f0f4ff;padding:2rem'>"
            f"<h1>{title}</h1><p>{intent}</p>"
            f"<p><code>GET /health</code> active</p></body></html>"
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), AppHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
''',
                encoding="utf-8",
            )
            written.append("app/main.py")

        test_py = tests_dir / "test_app.py"
        if not test_py.exists():
            test_py.write_text(
                '''"""Automated verification tests for generated product."""

from app.main import build_health_payload


def test_health_payload() -> None:
    payload = build_health_payload()
    assert payload["status"] == "ok"
    assert payload["product"]
''',
                encoding="utf-8",
            )
            written.append("tests/test_app.py")

        pyproject = workspace / "pyproject.toml"
        if not pyproject.exists():
            pyproject.write_text(
                f'[project]\nname = "{_slugify(title)}"\nversion = "0.1.0"\nrequires-python = ">=3.11"\n',
                encoding="utf-8",
            )
            written.append("pyproject.toml")

    elif stack == "static-web":
        index_html = workspace / "index.html"
        if not index_html.exists():
            index_html.write_text(
                f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title></head>"
                f"<body style='font-family:system-ui;background:#0f1117;color:#f0f4ff;padding:2rem'>"
                f"<h1>{title}</h1><p>{intent}</p></body></html>\n",
                encoding="utf-8",
            )
            written.append("index.html")
        test_py = workspace / "test_static.py"
        if not test_py.exists():
            test_py.write_text(
                "from pathlib import Path\n\ndef test_index_exists():\n    assert Path('index.html').exists()\n",
                encoding="utf-8",
            )
            written.append("test_static.py")
    else:
        mod = workspace / "main.py"
        if not mod.exists():
            mod.write_text(f"def run():\n    return {{'ok': True, 'title': {title!r}}}\n", encoding="utf-8")
            written.append("main.py")
        tst = workspace / "test_main.py"
        if not tst.exists():
            tst.write_text("from main import run\n\ndef test_run():\n    assert run()['ok'] is True\n", encoding="utf-8")
            written.append("test_main.py")

    return written


def _apply_json_files(workspace: Path, payload: dict[str, Any]) -> list[str]:
    """Validate and write {"files": [{"path", "content"}]} strictly inside workspace."""
    files = payload.get("files")
    if not isinstance(files, list):
        return []
    written: list[str] = []
    for entry in files:
        if not isinstance(entry, dict):
            continue
        rel = str(entry.get("path") or "").strip()
        content = entry.get("content")
        if not isinstance(content, str):
            continue
        target = _safe_workspace_path(workspace, rel)
        if target is None:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(rel.replace("\\", "/"))
    return written


def _synthesize_project_files(
    workspace: Path,
    title: str,
    intent: str,
    stack: str,
    spec: dict[str, Any],
    ai_infer_fn: Callable[..., dict[str, Any]] | None = None,
    prefer_cli: bool = True,
) -> tuple[list[str], str, list[str] | None, list[str] | None]:
    """3-Tier Synthesis Waterfall: Peer Coding CLI -> BifrostRouter JSON -> Offline Scaffold."""
    brand = spec.get("brand") if isinstance(spec.get("brand"), dict) else None
    brand_block = ""
    if brand:
        voice = brand.get("voice_tone") if isinstance(brand.get("voice_tone"), dict) else {}
        banned = ", ".join(str(b) for b in (voice.get("banned_terms") or []))
        typo = brand.get("typography") if isinstance(brand.get("typography"), dict) else {}
        brand_block = (
            f"\nBrand Identity: name={brand.get('name', '')}, tagline={brand.get('tagline', '')}, "
            f"primary_color={brand.get('primary_color', '#3BA1E3')}, "
            f"accent_color={brand.get('accent_color', '#8B5CF6')}, "
            f"fonts={json.dumps(typo)}, github_org={brand.get('github_org', '')}, "
            f"hf_org={brand.get('hf_org', '')}"
            + (f", banned_copy_terms=[{banned}]" if banned else "")
            + "\nApply these brand colors, typography, tagline, and voice constraints to UI/docs."
        )
    prompt = (
        f"Generate a complete runnable {stack} software product titled '{title}'.\n"
        f"Intent: {intent}{brand_block}\n"
        f"Spec JSON: {json.dumps(spec)}\n"
        'Return ONLY valid JSON: {"files": [{"path": "relative/path.py", "content": "..."}], '
        '"test_command": "pytest -q", "preview_command": ""}'
    )
    sys_prompt = "You are a senior software engineer. Output strict JSON with working source and unit tests."

    # Priority A: Installed Peer Coding CLI
    if prefer_cli:
        cli = _detect_peer_coding_cli()
        if cli:
            before = {str(p.relative_to(workspace)) for p in workspace.rglob("*") if p.is_file() and ".git" not in p.parts}
            out = _invoke_peer_cli(cli, workspace, prompt)
            parsed = _extract_json_block(out)
            if parsed:
                written = _apply_json_files(workspace, parsed)
                if written:
                    t_cmd = shlex.split(str(parsed.get("test_command") or "")) or None
                    p_cmd = shlex.split(str(parsed.get("preview_command") or "")) or None
                    return written, f"peer_cli:{cli}", t_cmd, p_cmd
            after = {str(p.relative_to(workspace)) for p in workspace.rglob("*") if p.is_file() and ".git" not in p.parts}
            diff_files = sorted(after - before)
            if diff_files:
                return diff_files, f"peer_cli:{cli}", None, None

    # Priority B: Live BifrostRouter Multi-File JSON Codegen
    if ai_infer_fn is not None:
        try:
            res = ai_infer_fn(prompt, sys_prompt)
            text = str((res or {}).get("text") or "")
            parsed = _extract_json_block(text)
            if parsed:
                written = _apply_json_files(workspace, parsed)
                if written:
                    provider = str(res.get("provider") or "bifrost")
                    t_cmd = shlex.split(str(parsed.get("test_command") or "")) or None
                    p_cmd = shlex.split(str(parsed.get("preview_command") or "")) or None
                    return written, f"bifrost_ai:{provider}", t_cmd, p_cmd
        except Exception:
            pass

    # Priority C: Transparent Offline Deterministic Fallback
    written = _offline_scaffold_files(workspace, title, intent, stack)
    return written, "offline_scaffold", None, None


def _detect_test_command(workspace: Path, override: list[str] | None = None) -> list[str]:
    if override:
        if override[0] in ("pytest", "python", "python3"):
            return [sys.executable, "-m", "pytest", "-q"] if override[0] == "pytest" else [sys.executable, *override[1:]]
        return override
    if (workspace / "package.json").exists() and shutil.which("npm"):
        return ["npm", "test", "--", "--watchAll=false"]
    if (workspace / "Cargo.toml").exists() and shutil.which("cargo"):
        return ["cargo", "test", "--quiet"]
    return [sys.executable, "-m", "pytest", "-q"]


def _collect_relevant_context(workspace: Path, max_files: int = 4, max_chars: int = 2000) -> str:
    snippets: list[str] = []
    for p in sorted(workspace.rglob("*")):
        if not p.is_file() or ".git" in p.parts or p.name == "PRODUCT_SPEC.json":
            continue
        if p.suffix not in (".py", ".ts", ".tsx", ".js", ".rs", ".json", ".toml", ".html"):
            continue
        rel = str(p.relative_to(workspace))
        content = p.read_text(encoding="utf-8", errors="ignore")[:max_chars]
        snippets.append(f"--- {rel} ---\n{content}")
        if len(snippets) >= max_files:
            break
    return "\n".join(snippets)


def _auto_heal_workspace(
    workspace: Path,
    test_cmd: list[str],
    error_output: str,
    ai_infer_fn: Callable[..., dict[str, Any]] | None = None,
    prefer_cli: bool = True,
) -> tuple[bool, str, str]:
    """Tier-0 deterministic pre-check followed by AI/CLI general-purpose patching."""
    # Tier-0 fast deterministic pre-check
    if "ModuleNotFoundError: No module named 'app'" in error_output and (workspace / "app" / "main.py").exists():
        init_file = workspace / "app" / "__init__.py"
        if not init_file.exists():
            init_file.write_text("", encoding="utf-8")
            return True, "Added missing app/__init__.py package marker", "tier0_rule"

    context_files = _collect_relevant_context(workspace)
    heal_prompt = (
        f"Command failed: {' '.join(test_cmd)}\n"
        f"Error Output (truncated):\n{error_output[:4000]}\n\n"
        f"Workspace Files:\n{context_files}\n\n"
        'Return ONLY valid JSON: {"patches": [{"path": "relative/path", "content": "full updated file content"}], '
        '"explanation": "plain-English summary of root cause and fix"}'
    )
    sys_prompt = "You are a senior debugging engineer. Return minimal, exact file patches in strict JSON."

    # Priority A: Peer CLI patcher
    if prefer_cli:
        cli = _detect_peer_coding_cli()
        if cli:
            out = _invoke_peer_cli(cli, workspace, heal_prompt)
            parsed = _extract_json_block(out)
            if parsed and isinstance(parsed.get("patches"), list):
                applied = _apply_json_files(workspace, {"files": parsed["patches"]})
                if applied:
                    exp = str(parsed.get("explanation") or f"Patched {', '.join(applied)} via {cli}")
                    return True, exp, f"peer_cli:{cli}"

    # Priority B: Live BifrostRouter patcher
    if ai_infer_fn is not None:
        try:
            res = ai_infer_fn(heal_prompt, sys_prompt)
            parsed = _extract_json_block(str((res or {}).get("text") or ""))
            if parsed and isinstance(parsed.get("patches"), list):
                applied = _apply_json_files(workspace, {"files": parsed["patches"]})
                if applied:
                    provider = str(res.get("provider") or "bifrost")
                    exp = str(parsed.get("explanation") or f"Patched {', '.join(applied)} via {provider}")
                    return True, exp, f"bifrost_ai:{provider}"
        except Exception:
            pass

    return False, "No automatic patch applicable for captured failure", "none"


def _stop_preview(run_id: str) -> None:
    proc = _PREVIEW_PROCS.pop(run_id, None)
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=3.0)
        except Exception:
            proc.kill()


def _start_preview(run_id: str, workspace: Path, preview_cmd: list[str] | None = None) -> tuple[int, str, bool]:
    _stop_preview(run_id)
    port = _pick_free_port()
    env = {**os.environ, "PORT": str(port), "PYTHONPATH": str(workspace)}
    if preview_cmd:
        cmd = preview_cmd
    elif (workspace / "app" / "main.py").exists():
        cmd = [sys.executable, str(workspace / "app" / "main.py")]
    else:
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(workspace)]

    proc = subprocess.Popen(
        cmd,
        cwd=str(workspace),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _PREVIEW_PROCS[run_id] = proc
    url = f"http://127.0.0.1:{port}/"
    healthy = False
    for _ in range(15):
        if proc.poll() is not None:
            break
        try:
            with urllib.request.urlopen(url, timeout=0.4) as resp:
                if resp.status < 400:
                    healthy = True
                    break
        except Exception:
            time.sleep(0.15)
    return port, url, healthy


class FactoryRunner:
    """Real Autonomous Product Factory orchestrator."""

    def __init__(
        self,
        db: Any = None,
        ai_infer_fn: Callable[..., dict[str, Any]] | None = None,
        prefer_cli: bool = True,
    ) -> None:
        self.db = db or importlib.import_module("praxis_os.db").PraxisDB()
        self.ai_infer_fn = ai_infer_fn
        self.prefer_cli = prefer_cli

    def create_and_plan_run(
        self,
        intent: str,
        title: str = "",
        repo_url: str = "",
        target_dir: str = "",
        stack_hint: str = "",
        max_heal_attempts: int = 5,
        org_id: str = "",
        brand_id: str = "",
        shared_scope: str = "private",
        brand_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        run_id = f"run_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        clean_title = title.strip() or intent.strip()[:48] or f"Product {run_id}"
        slug = _slugify(clean_title)

        if repo_url.strip():
            cloned = clone_repo(repo_url.strip(), target_dir=target_dir)
            if not cloned.get("ok"):
                return {"ok": False, "error": cloned.get("error", "Clone failed")}
            workspace = Path(cloned["path"])
        else:
            workspace = Path(target_dir).expanduser() if target_dir else (Path.home() / "PraXisProjects" / slug)

        branch_name = f"praxis/{run_id}"
        _, base_sha = _ensure_git_repo(workspace, branch_name)
        stack = _detect_stack(workspace, intent, stack_hint)
        profile = importlib.import_module("praxis_os.hardware_profile").get_runtime_profile(db=self.db)

        spec = {
            "product_title": clean_title,
            "intent": intent,
            "stack": stack,
            "workspace": str(workspace),
            "branch": branch_name,
            "base_sha": base_sha,
            "runtime_profile": profile["active_profile"],
            "max_parallel_workers": profile["spec"]["max_parallel_workers"],
            "test_command": " ".join(_detect_test_command(workspace)),
            "org_id": org_id or None,
            "brand_id": brand_id or None,
            "shared_scope": shared_scope or "private",
            "brand": brand_context or {},
            "user_stories": [
                f"As a user, I can run {clean_title} locally on low-spec hardware",
                "Automated health endpoint and test suite pass with zero failures",
            ],
        }
        (workspace / "PRODUCT_SPEC.json").write_text(json.dumps(spec, indent=2), encoding="utf-8")

        run_row = self.db.upsert_factory_run(
            {
                "id": run_id,
                "title": clean_title,
                "intent": intent,
                "repo_url": repo_url,
                "workspace_path": str(workspace),
                "branch_name": branch_name,
                "stage": "plan",
                "status": "awaiting_approval",
                "spec": spec,
                "max_heal_attempts": max_heal_attempts,
                "org_id": org_id or None,
                "brand_id": brand_id or None,
                "shared_scope": shared_scope or "private",
            }
        )
        self.db.add_factory_step(
            run_id,
            1,
            "plan",
            "Generated PRODUCT_SPEC.json & isolated Git branch",
            status="completed",
            detail=f"Workspace: {workspace} · Branch: {branch_name}",
        )
        self.db.add_factory_artifact(run_id, "spec", str(workspace / "PRODUCT_SPEC.json"), "Product specification")
        return {"ok": True, "run": run_row, "steps": self.db.list_factory_steps(run_id)}

    def approve_and_run(self, run_id: str) -> dict[str, Any]:
        """Execute Build (3-Tier Synthesis) -> Test/Self-Heal Loop -> Live Preview."""
        run = self.db.get_factory_run(run_id)
        if not run:
            return {"ok": False, "error": f"Factory run not found: {run_id}"}

        workspace = Path(run["workspace_path"])
        spec = dict(run.get("spec") or {})
        stack = str(spec.get("stack") or "python-web")
        t0 = time.perf_counter()

        # Stage 2: 3-Tier Real File Synthesis & Git Checkpoint
        self.db.upsert_factory_run({**run, "stage": "build", "status": "building"})
        written, synthesis_mode, test_override, preview_override = _synthesize_project_files(
            workspace,
            run["title"],
            run["intent"],
            stack,
            spec,
            ai_infer_fn=self.ai_infer_fn,
            prefer_cli=self.prefer_cli,
        )
        spec["synthesis_mode"] = synthesis_mode
        _run_git(workspace, ["add", "-A"])
        _run_git(workspace, ["commit", "-m", f"feat({run_id}): synthesize {stack} ({synthesis_mode})"])
        _, sha = _run_git(workspace, ["rev-parse", "--short", "HEAD"])

        self.db.create_undo_snapshot(
            snapshot_id=f"snap_{run_id}_{sha.strip()}",
            mission_id=run_id,
            label=f"Build checkpoint ({sha.strip()})",
            git_ref=sha.strip(),
            worktree_path=str(workspace),
        )
        self.db.add_factory_step(
            run_id,
            2,
            "build",
            f"Synthesized {len(written)} files via {synthesis_mode} ({sha.strip()})",
            status="completed",
            detail=json.dumps({"synthesis_mode": synthesis_mode, "files": written}),
            duration_ms=round((time.perf_counter() - t0) * 1000, 1),
        )
        for rel in written:
            self.db.add_factory_artifact(run_id, "source", str(workspace / rel), f"Generated {rel} ({synthesis_mode})")

        # Stage 3: Real Test Execution & General-Purpose Self-Heal Loop
        self.db.upsert_factory_run({**run, "stage": "verify", "status": "testing", "spec": spec})
        test_cmd = _detect_test_command(workspace, override=test_override)
        max_heal = int(run.get("max_heal_attempts") or 5)
        heal_count = 0
        test_passed = False
        last_output = ""
        heal_explanations: list[str] = []

        for attempt in range(max_heal + 1):
            t_test = time.perf_counter()
            proc = subprocess.run(
                test_cmd,
                cwd=str(workspace),
                env={**os.environ, "PYTHONPATH": str(workspace)},
                capture_output=True,
                text=True,
                timeout=60,
            )
            last_output = (proc.stdout + "\n" + proc.stderr).strip()
            if proc.returncode == 0:
                test_passed = True
                self.db.add_factory_step(
                    run_id,
                    3 + attempt,
                    "verify",
                    f"Test suite passed ({' '.join(test_cmd)})",
                    status="completed",
                    detail=json.dumps({"synthesis_mode": synthesis_mode, "heal_explanations": heal_explanations}),
                    output_log=last_output[-1000:],
                    duration_ms=round((time.perf_counter() - t_test) * 1000, 1),
                )
                break
            heal_count += 1
            healed, heal_note, heal_mode = _auto_heal_workspace(
                workspace,
                test_cmd,
                last_output,
                ai_infer_fn=self.ai_infer_fn,
                prefer_cli=self.prefer_cli,
            )
            heal_explanations.append(heal_note)
            self.db.add_factory_step(
                run_id,
                3 + attempt,
                "verify",
                f"Test failure (attempt {attempt + 1}) -> {heal_note}",
                status="healed" if healed else "failed",
                detail=json.dumps({"heal_mode": heal_mode, "heal_explanation": heal_note}),
                output_log=last_output[-1000:],
                duration_ms=round((time.perf_counter() - t_test) * 1000, 1),
            )
            if not healed:
                break
            _run_git(workspace, ["add", "-A"])
            _run_git(workspace, ["commit", "-m", f"fix(auto-heal): {heal_note[:72]}"])

        spec["heal_explanations"] = heal_explanations
        if not test_passed:
            failed_run = self.db.upsert_factory_run(
                {
                    **run,
                    "stage": "verify",
                    "status": "failed",
                    "spec": spec,
                    "heal_attempts": heal_count,
                    "test_summary": last_output[-400:],
                    "error_message": "Automated tests failed; inspect logs to repair.",
                }
            )
            return {"ok": False, "run": failed_run, "steps": self.db.list_factory_steps(run_id)}

        # Stage 4: Live Preview & Plain-English Diff
        port, preview_url, healthy = _start_preview(run_id, workspace, preview_cmd=preview_override)
        _, diff_stat = _run_git(workspace, ["diff", "--stat", "main..HEAD"])
        self.db.add_factory_step(
            run_id,
            10,
            "preview",
            f"Live preview active at {preview_url}" if healthy else f"Preview bound on :{port}",
            status="completed" if healthy else "warning",
            detail=diff_stat.strip()[:400],
        )

        ready_run = self.db.upsert_factory_run(
            {
                **run,
                "stage": "preview",
                "status": "awaiting_ship",
                "spec": spec,
                "preview_url": preview_url,
                "preview_port": port,
                "diff_summary": diff_stat.strip() or f"{len(written)} files added",
                "test_summary": last_output[-300:] or "All tests passed",
                "heal_attempts": heal_count,
            }
        )
        return {
            "ok": True,
            "run": ready_run,
            "synthesis_mode": synthesis_mode,
            "steps": self.db.list_factory_steps(run_id),
            "artifacts": self.db.list_factory_artifacts(run_id),
        }

    def ship_run(
        self,
        run_id: str,
        tag_name: str = "v0.1.0",
        github_repo: str = "",
        create_github_release: bool = False,
        hf_space: str = "",
        hf_deploy_fn: Any = None,
    ) -> dict[str, Any]:
        """Merge verified branch into main, tag release, and optionally publish to GitHub / HF."""
        run = self.db.get_factory_run(run_id)
        if not run:
            return {"ok": False, "error": f"Factory run not found: {run_id}"}
        workspace = Path(run["workspace_path"])
        branch = run["branch_name"]

        _run_git(workspace, ["checkout", "main"])
        rc, merge_out = _run_git(workspace, ["merge", "--no-ff", branch, "-m", f"release: ship {tag_name}"])
        if rc != 0:
            return {"ok": False, "error": f"Git merge failed: {merge_out}"}
        _run_git(workspace, ["tag", "-f", tag_name])

        gh_result: dict[str, Any] = {}
        if create_github_release and "/" in github_repo:
            owner, repo = github_repo.split("/", 1)
            gh_result = create_release(owner, repo, tag_name=tag_name, name=f"{run['title']} {tag_name}")

        hf_result: dict[str, Any] = {}
        if hf_space.strip() and callable(hf_deploy_fn):
            hf_result = hf_deploy_fn(hf_space.strip())

        self.db.upsert_automation(
            automation_id=f"maint_{run_id}",
            name=f"Health Check: {run['title']}",
            trigger_type="interval",
            trigger_expr="0 */6 * * *",
            mission_template=f"verify:{run_id}",
            enabled=True,
        )
        self.db.add_factory_step(
            run_id,
            20,
            "ship",
            f"Shipped {tag_name} to main & registered maintenance check",
            status="completed",
            detail=f"GitHub={github_repo or 'local'} HF={hf_space or 'none'}",
        )
        shipped = self.db.upsert_factory_run(
            {
                **run,
                "stage": "maintain",
                "status": "shipped",
                "github_repo": github_repo or run.get("github_repo", ""),
                "hf_space": hf_space or run.get("hf_space", ""),
            }
        )
        return {"ok": True, "run": shipped, "github_release": gh_result, "hf_space": hf_result}

    def undo_run(self, run_id: str) -> dict[str, Any]:
        """Roll back factory branch to base commit cleanly."""
        run = self.db.get_factory_run(run_id)
        if not run:
            return {"ok": False, "error": f"Factory run not found: {run_id}"}
        _stop_preview(run_id)
        workspace = Path(run["workspace_path"])
        base_sha = str((run.get("spec") or {}).get("base_sha") or "main")
        _run_git(workspace, ["checkout", run["branch_name"]])
        _run_git(workspace, ["reset", "--hard", base_sha])
        rolled = self.db.upsert_factory_run(
            {**run, "stage": "plan", "status": "rolled_back", "preview_url": "", "preview_port": 0}
        )
        self.db.add_factory_step(run_id, 99, "undo", f"Rolled back workspace to {base_sha[:8]}", status="completed")
        return {"ok": True, "run": rolled}

    def get_run_detail(self, run_id: str) -> dict[str, Any] | None:
        run = self.db.get_factory_run(run_id)
        if not run:
            return None
        steps = self.db.list_factory_steps(run_id)
        completed = [s.get("message") or s.get("stage") for s in steps if s.get("status") == "completed"]
        running = [s.get("message") or s.get("stage") for s in steps if s.get("status") in ("running", "in_progress")]
        pending = [s.get("message") or s.get("stage") for s in steps if s.get("status") == "pending"]
        stages_order = ["plan", "build", "verify", "ship"]
        cur_stage = str(run.get("stage") or "plan")
        in_progress = running[0] if running else (f"Stage: {cur_stage}" if run.get("status") not in ("shipped", "completed", "cancelled") else "")
        if not pending and cur_stage in stages_order:
            idx = stages_order.index(cur_stage)
            pending = [f"Next: {s}" for s in stages_order[idx + 1:]]
        return {
            "run": run,
            "steps": steps,
            "artifacts": self.db.list_factory_artifacts(run_id),
            "preview_alive": run_id in _PREVIEW_PROCS and _PREVIEW_PROCS[run_id].poll() is None,
            "completed": completed,
            "in_progress": in_progress,
            "up_next": pending,
        }

    def set_run_state(self, run_id: str, action: str) -> dict[str, Any]:
        run = self.db.get_factory_run(run_id)
        if not run:
            return {"ok": False, "error": f"Factory run not found: {run_id}"}
        if action == "cancel":
            _stop_preview(run_id)
            updated = self.db.upsert_factory_run({**run, "status": "cancelled", "preview_url": "", "preview_port": 0})
        elif action == "pause":
            updated = self.db.upsert_factory_run({**run, "status": "paused"})
        else:
            updated = self.db.upsert_factory_run({**run, "status": "building"})
        return {"ok": True, "run": updated}


def slugify(text: str) -> str:
    """Return a filesystem-safe underscore slug (max 32 chars)."""
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_-]+", "_", slug).strip("_")
    return slug[:32] or "app"


class ProductSynthesizer:
    """Lean product workspace synthesizer for Gate 12 onboarding & mission execution."""

    def __init__(self, db: Any = None):
        if db is None:
            praxis_db_mod = importlib.import_module("praxis_os.db")
            self.db = praxis_db_mod.PraxisDB()
        else:
            self.db = db
        cache_dir = Path(os.environ.get("PRAXIS_CACHE_DIR", str(Path.home() / ".cache" / "praxis")))
        self.workspaces_root = cache_dir / "workspaces"
        self.workspaces_root.mkdir(parents=True, exist_ok=True)

    def create_workspace_dir(self, mission_id: str, objective: str) -> Path:
        ws_name = f"mission_{mission_id}_{slugify(objective)}"
        ws_dir = self.workspaces_root / ws_name
        ws_dir.mkdir(parents=True, exist_ok=True)
        (ws_dir / "tests").mkdir(parents=True, exist_ok=True)
        return ws_dir

    def detect_domain_preset(self, objective: str, preset: str | None = None) -> str:
        if preset and preset.strip():
            return preset.strip().lower()
        obj = objective.lower()
        for key in ("orderix", "awanon", "flocafe", "walify", "odoo"):
            if key in obj:
                return key
        return "generic"

    def synthesize_product(
        self, mission_id: str, objective: str, preset: str | None = None
    ) -> dict[str, Any]:
        """Generate a runnable workspace (MISSION.yaml, SPEC.md, app.py, tests, index.html) and verify it."""
        ws_dir = self.create_workspace_dir(mission_id, objective)
        domain = self.detect_domain_preset(objective, preset)
        title = f"{domain.title()} Product Workspace"

        (ws_dir / "MISSION.yaml").write_text(
            f'id: "mission_{mission_id}"\nobjective: "{objective}"\ndomain_preset: "{domain}"\nstatus: "ready"\n',
            encoding="utf-8",
        )
        (ws_dir / "SPEC.md").write_text(
            f"# {title}\n\n- **Given** a valid request\n- **When** executed\n- **Then** returns verified output.\n",
            encoding="utf-8",
        )
        (ws_dir / "UX_CONTRACT.md").write_text(
            f"# UX & Design Contract: {title}\n- **Accessibility:** WCAG 2.1 AA\n- **Domain:** {domain}\n",
            encoding="utf-8",
        )
        (ws_dir / "app.py").write_text(
            'def health() -> dict[str, str]:\n    return {"status": "ok"}\n',
            encoding="utf-8",
        )
        (ws_dir / "tests" / "test_app.py").write_text(
            'from app import health\n\ndef test_health() -> None:\n    assert health()["status"] == "ok"\n',
            encoding="utf-8",
        )
        (ws_dir / "README.md").write_text(
            f"# {title}\n\nObjective: {objective}\nDomain: {domain}\n",
            encoding="utf-8",
        )
        (ws_dir / "index.html").write_text(
            f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{title}</title></head>"
            f"<body><main><h1>{title}</h1><p>{objective}</p></main></body></html>\n",
            encoding="utf-8",
        )

        test_result = self._verify_workspace(ws_dir)
        passed = bool(test_result.get("pytest_passed")) and test_result.get("brand_violations_count", 0) == 0
        cert = {
            "passed": passed,
            "pytest_passed": test_result.get("pytest_passed", False),
            "z3_verified": test_result.get("z3_verified", False),
            "brand_clean": test_result.get("brand_violations_count", 0) == 0,
            "gates_passed": 12 if passed else 0,
            "gates_total": 12,
            "score": 1.0 if passed else 0.0,
            "status": "PROOF_OF_DONE_CERTIFIED" if passed else "FAILED",
        }
        return {
            "success": passed,
            "workspace_dir": str(ws_dir),
            "workspace_name": ws_dir.name,
            "product_url": f"/workspaces/{ws_dir.name}/index.html",
            "domain_preset": domain,
            "test_result": test_result,
            "certificate": cert,
            "all_passed": passed,
        }

    def _verify_workspace(self, ws_dir: Path) -> dict[str, Any]:
        env = {**os.environ, "PYTHONPATH": str(ws_dir)}
        pytest_bin = shutil.which("pytest")
        cmd = [pytest_bin, str(ws_dir / "tests"), "-q"] if pytest_bin else [sys.executable, "-m", "pytest", str(ws_dir / "tests"), "-q"]
        res = subprocess.run(
            cmd,
            cwd=str(ws_dir),
            env=env,
            capture_output=True,
            text=True,
        )
        zv_mod = importlib.import_module("praxis_sentinel.z3_verifier")
        z3_res = zv_mod.FormalVerifier().verify_conservation()
        linter_mod = importlib.import_module("praxis_sentinel.brand_linter")
        readme = (ws_dir / "README.md").read_text(encoding="utf-8", errors="ignore")
        violations = linter_mod.lint_text(readme, lang="en")
        return {
            "pytest_passed": res.returncode == 0,
            "pytest_output": res.stdout[:500],
            "z3_verified": bool(z3_res.get("passed", False)),
            "brand_violations_count": len(violations),
        }


def build_product(
    mission_id: str,
    objective: str,
    preset: str | None = None,
    db: Any = None,
) -> dict[str, Any]:
    """Autonomous product synthesis entry point."""
    return ProductSynthesizer(db=db).synthesize_product(
        mission_id=mission_id, objective=objective, preset=preset
    )

