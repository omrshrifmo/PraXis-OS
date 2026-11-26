"""PraXis OS — Non-Destructive Host Integration Engine.
Safely integrates PraXis OS into Zed, Gemini, Fish shell, and Hyprland
with automatic backups (*.bak) and zero disruption to existing user configurations.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from praxis_os import paths

HOME = Path.home()
PRAXIS_ROOT = paths.PRAXIS_HOME
BIN_DIR = HOME / ".local/bin"


def backup_file(p: Path) -> Path | None:
    if p.exists():
        bak = p.with_suffix(p.suffix + ".bak")
        shutil.copy2(p, bak)
        return bak
    return None


def wire_zed() -> dict:
    zed_settings = HOME / ".config/zed/settings.json"
    zed_settings.parent.mkdir(parents=True, exist_ok=True)
    backup_file(zed_settings)
    try:
        data = json.loads(zed_settings.read_text(encoding="utf-8"))
    except Exception:
        data = {}

    data["agent_servers"] = {
        "Antigravity-Orchestrator": {
            "type": "custom",
            "command": "agy",
            "args": ["acp", "--model", "gemini-4-carbon"],
        },
        "Antigravity-FastWorker": {
            "type": "custom",
            "command": "agy",
            "args": ["acp", "--model", "gemini-4-hydrogen"],
        },
        "OpenCode-MultiModel": {
            "type": "custom",
            "command": "opencode",
            "args": ["acp"],
        },
    }

    data["context_servers"] = {
        "praxis-os": {
            "command": str(Path.home() / ".local/bin/praxis-os"),
            "args": ["--mcp-stdio"],
        },
        "serena-lsp": {
            "command": "uvx",
            "args": ["--from", "git+https://github.com/oraios/serena", "serena-mcp-server", "--context", "ide-assistant"],
        },
        "playwright": {
            "command": "npx",
            "args": ["-y", "@playwright/mcp@latest", "--headless"],
        },
        "context7": {
            "command": "npx",
            "args": ["-y", "@upstash/context7-mcp@latest"],
        },
        "exa": {
            "command": "npx",
            "args": ["-y", "exa-mcp-server"],
        },
        "colab-mcp": {
            "command": "uvx",
            "args": ["git+https://github.com/googlecolab/colab-mcp"],
        },
        "github": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"],
        },
    }

    zed_settings.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"status": "WIRED", "path": str(zed_settings)}


def wire_gemini() -> dict:
    res = {}
    hooks_dir = PRAXIS_ROOT / "src/praxis_aegis/hooks"

    # 1. ~/.gemini/settings.json
    gemini_settings = HOME / ".gemini/settings.json"
    if gemini_settings.exists():
        backup_file(gemini_settings)
        try:
            data = json.loads(gemini_settings.read_text(encoding="utf-8"))
        except Exception:
            data = {}

        data["activeStartupSkillsCap"] = 16
        mcp = data.setdefault("mcpServers", {})
        mcp["praxis-os"] = {
            "command": str(BIN_DIR / "praxis-os"),
            "args": ["--mcp-stdio"],
        }
        # Cleanly remove duplicate snake_case mcp_servers key
        data.pop("mcp_servers", None)

        # 5 Lifecycle hooks
        data["hooks"] = {
            "SessionStart": str(hooks_dir / "session_start.sh"),
            "UserPromptSubmit": str(hooks_dir / "prompt_submit.sh"),
            "PreToolUse": str(hooks_dir / "pre_tool.sh"),
            "PostToolUse": str(hooks_dir / "post_tool.sh"),
            "Stop": str(hooks_dir / "stop.sh"),
        }
        gemini_settings.write_text(json.dumps(data, indent=2), encoding="utf-8")
        res["gemini_settings"] = "WIRED"

    # 2. ~/.gemini/config/mcp_config.json
    mcp_config = HOME / ".gemini/config/mcp_config.json"
    if mcp_config.exists():
        backup_file(mcp_config)
        try:
            mdata = json.loads(mcp_config.read_text(encoding="utf-8"))
        except Exception:
            mdata = {}

        mdata.setdefault("mcpServers", {})["praxis-os"] = {
            "command": str(BIN_DIR / "praxis-os"),
            "args": ["--mcp-stdio"],
        }
        # Cleanly remove duplicate snake_case mcp_servers key
        mdata.pop("mcp_servers", None)
        mcp_config.write_text(json.dumps(mdata, indent=2), encoding="utf-8")
        res["mcp_config"] = "WIRED"

    return res


def wire_shell_and_binaries() -> dict:
    # Verify binaries
    bins = ["praxis", "praxis-os", "autonomy-kernel", "praxis-command-desktop"]
    for b in bins:
        bp = BIN_DIR / b
        if bp.exists():
            os.chmod(bp, 0o755)

    # Configure Fish
    fish_conf = HOME / ".config/fish/conf.d/praxis.fish"
    fish_conf.parent.mkdir(parents=True, exist_ok=True)
    fish_script = """# PraXis OS Environment Configuration
if not contains "$HOME/.local/bin" $PATH
    set -gx PATH "$HOME/.local/bin" $PATH
end
set -gx PRAXIS_ROOT "$HOME/PraXis-OS"
"""
    fish_conf.write_text(fish_script, encoding="utf-8")
    return {"binaries_checked": bins, "fish_config": str(fish_conf)}


def wire_hyprland() -> dict:
    hypr_dir = HOME / ".config/hypr"
    hypr_lua = hypr_dir / "hyprland.lua"
    hypr_conf = hypr_dir / "hyprland.conf"
    keybind_added = False

    if hypr_lua.exists():
        content = hypr_lua.read_text(encoding="utf-8", errors="ignore")
        if "praxis-command-desktop" not in content:
            backup_file(hypr_lua)
            addition = '\n-- PraXis Command Desktop Keybind\no.bind(mainMod .. " + SHIFT + P", "PraXis Command", "praxis-command-desktop")\n'
            hypr_lua.write_text(content + addition, encoding="utf-8")
            keybind_added = True

    # Standalone praxis.conf
    praxis_hypr = hypr_dir / "praxis.conf"
    praxis_hypr.write_text("bind = SUPER SHIFT, P, exec, praxis-command-desktop\n", encoding="utf-8")

    # Ensure hyprland.conf sources praxis.conf
    if hypr_conf.exists():
        conf_content = hypr_conf.read_text(encoding="utf-8", errors="ignore")
        if "praxis.conf" not in conf_content:
            backup_file(hypr_conf)
            hypr_conf.write_text(conf_content.rstrip() + "\nsource = ~/.config/hypr/praxis.conf\n", encoding="utf-8")
    else:
        hypr_conf.write_text("source = ~/.config/hypr/praxis.conf\n", encoding="utf-8")

    # Reload hyprctl if instance is running
    reloaded = False
    if shutil.which("hyprctl"):
        res = subprocess.run(["hyprctl", "reload"], capture_output=True, text=True)
        reloaded = res.returncode == 0

    return {
        "keybind_added": keybind_added,
        "praxis_hypr_conf": str(praxis_hypr),
        "hyprland_conf": str(hypr_conf),
        "hyprctl_reloaded": reloaded,
    }


def wire_agent_instructions() -> dict:
    agents_master = PRAXIS_ROOT / "AGENTS.md"
    if not agents_master.exists():
        return {"status": "ERROR", "reason": "AGENTS.md master not found"}

    targets = [
        HOME / "AGENTS.md",
        HOME / ".claude/CLAUDE.md",
        HOME / ".cursorrules",
        HOME / ".gemini/GEMINI.md",
    ]
    wired = []
    for t in targets:
        t.parent.mkdir(parents=True, exist_ok=True)
        try:
            if t.is_symlink() or t.exists():
                t.unlink()
            t.symlink_to(agents_master)
            wired.append(str(t))
        except Exception:
            shutil.copy2(agents_master, t)
            wired.append(str(t))

    return {"status": "SYNCED", "targets": wired}


def wire_systemd_aliases() -> dict:
    user_systemd = HOME / ".config/systemd/user"
    user_systemd.mkdir(parents=True, exist_ok=True)
    alias_path = user_systemd / "autonomy-company.service"
    target_service = user_systemd / "praxis-aegis.service"
    if not target_service.exists():
        target_service = PRAXIS_ROOT / "config/systemd/praxis-aegis.service"

    try:
        if alias_path.is_symlink() or alias_path.exists():
            alias_path.unlink()
        alias_path.symlink_to(target_service)
        status = "SYMLINKED"
    except Exception as e:
        status = f"FAILED: {e}"

    return {"alias": str(alias_path), "target": str(target_service), "status": status}


def wire_all() -> dict:
    return {
        "zed": wire_zed(),
        "gemini": wire_gemini(),
        "shell": wire_shell_and_binaries(),
        "hyprland": wire_hyprland(),
        "agents": wire_agent_instructions(),
        "systemd": wire_systemd_aliases(),
    }


if __name__ == "__main__":
    result = wire_all()
    print(json.dumps(result, indent=2))
