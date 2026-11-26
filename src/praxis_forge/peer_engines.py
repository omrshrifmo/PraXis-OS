"""PraXis Forge — 11 Peer Coding Engine Adapters"""
import os
import shutil
import subprocess
from pathlib import Path

_WORKTREES_DIR = Path(os.environ.get('PRAXIS_CACHE_DIR', str(Path.home() / '.cache' / 'praxis'))) / 'worktrees'

# Each engine: name, binary, check_cmd, invoke_pattern, worktree_base
PEER_ENGINES: dict = {
    "agy": {
        "binary": "agy",
        "check": "agy --version",
        "worktree": str(_WORKTREES_DIR / "agy"),
        "invoke": "agy chat --no-interactive",
        "description": "Google Antigravity — primary AI coding agent",
    },
    "opencode": {
        "binary": "opencode",
        "check": "opencode --version",
        "worktree": str(_WORKTREES_DIR / "opencode"),
        "invoke": "opencode run",
        "description": "OpenCode — open-source AI coding agent",
    },
    "openhands": {
        "binary": "openhands",
        "check": "openhands --version",
        "worktree": str(_WORKTREES_DIR / "openhands"),
        "invoke": "openhands run --headless",
        "description": "OpenHands (formerly OpenDevin) — SWE agent",
    },
    "cline": {
        "binary": "cline",
        "check": "cline --version",
        "worktree": str(_WORKTREES_DIR / "cline"),
        "invoke": "cline --task",
        "description": "Cline — autonomous coding agent for VS Code",
    },
    "aider": {
        "binary": "aider",
        "check": "aider --version",
        "worktree": str(_WORKTREES_DIR / "aider"),
        "invoke": "aider --no-git --yes",
        "description": "Aider — AI pair programmer in the terminal",
    },
    "codex": {
        "binary": "codex",
        "check": "codex --version",
        "worktree": str(_WORKTREES_DIR / "codex"),
        "invoke": "codex --approval-mode full-auto",
        "description": "OpenAI Codex CLI — cloud-sandboxed coding agent",
    },
    "claude": {
        "binary": "claude",
        "check": "claude --version",
        "worktree": str(_WORKTREES_DIR / "claude"),
        "invoke": "claude --print",
        "description": "Anthropic Claude CLI — agentic coding assistant",
    },
    "goose": {
        "binary": "goose",
        "check": "goose --version",
        "worktree": str(_WORKTREES_DIR / "goose"),
        "invoke": "goose run --with-extension developer",
        "description": "Block Goose — open-source AI agent with extensions",
    },
    "open-interpreter": {
        "binary": "interpreter",
        "check": "interpreter --version",
        "worktree": str(_WORKTREES_DIR / "open-interpreter"),
        "invoke": "interpreter --os --safe_mode off --auto_run",
        "description": "Open Interpreter — natural language code executor",
    },
    "mini-swe-agent": {
        "binary": "sweagent",
        "check": "sweagent --version",
        "worktree": str(_WORKTREES_DIR / "mini-swe-agent"),
        "invoke": "sweagent run --agent.model.name",
        "description": "SWE-agent — autonomous software engineering agent",
    },
    "hermes": {
        "binary": "hermes",
        "check": "hermes --version",
        "worktree": str(_WORKTREES_DIR / "hermes"),
        "invoke": "hermes run --non-interactive",
        "description": "Self-improving open-source AI agent with autonomous skill creation (Nous Research)",
        "role": "Self-improving open-source AI agent with autonomous skill creation (Nous Research)",
    },
}

assert len(PEER_ENGINES) == 11, f"Expected 11 engines, got {len(PEER_ENGINES)}"


def check_available() -> dict[str, bool]:
    """Returns dict of engine -> bool (is available on PATH)."""
    return {name: bool(shutil.which(e["binary"])) for name, e in PEER_ENGINES.items()}


def get_available_engines() -> list[str]:
    """Return list of engine names currently available."""
    return [name for name, avail in check_available().items() if avail]


def invoke_engine(engine_name: str, task: str, cwd: str | None = None,
                  timeout: int = 300) -> dict:
    """
    Invoke a peer engine with a task string.
    Returns {"success": bool, "stdout": str, "stderr": str, "returncode": int}.
    """
    if engine_name not in PEER_ENGINES:
        return {"success": False, "error": f"Unknown engine: {engine_name}"}
    engine = PEER_ENGINES[engine_name]
    if not shutil.which(engine["binary"]):
        return {"success": False, "error": f"{engine['binary']} not on PATH"}
    cmd = engine["invoke"].split() + [task]
    try:
        result = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Timed out after {timeout}s"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}
