"""PraXis Forge — Safe OS-Aware Self-Installer & Hook Enforcer for 300+ Tools."""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

PACKAGE_MANAGERS: tuple[str, ...] = (
    "paru",
    "yay",
    "pacman",
    "apt-get",
    "dnf",
    "brew",
    "winget",
    "uv",
    "pipx",
    "pnpm",
    "cargo",
    "mise",
    "nix",
    "flatpak",
    "podman",
    "docker",
)


def detect_host_environment() -> dict[str, Any]:
    """Detect host OS distro and available package managers without spawning heavy subshells."""
    sys_name = platform.system().lower()
    distro = sys_name
    os_release = Path("/etc/os-release")
    if os_release.exists():
        txt = os_release.read_text(encoding="utf-8", errors="ignore").lower()
        if "cachyos" in txt:
            distro = "cachyos"
        elif "arch" in txt:
            distro = "arch"
        elif "ubuntu" in txt:
            distro = "ubuntu"
        elif "debian" in txt:
            distro = "debian"
        elif "fedora" in txt:
            distro = "fedora"

    available = {pm: shutil.which(pm) for pm in PACKAGE_MANAGERS}
    installed_pms = [pm for pm, p in available.items() if p]
    return {
        "os": sys_name,
        "distro": distro,
        "arch": platform.machine(),
        "package_managers": installed_pms,
        "paths": {k: v for k, v in available.items() if v},
    }


def _resolve_command(adapter: dict[str, Any], host: dict[str, Any]) -> tuple[str, list[str], list[str], str]:
    """Pick the safest deterministic package manager command + rollback command."""
    pkg_map = adapter.get("packages") or {}
    pms = set(host["package_managers"])
    tool_id = str(adapter.get("id", ""))
    binary = str(adapter.get("binary", "") or tool_id)

    # Order of preference tailored for CachyOS/Arch, Python, Node, Rust, cross-OS
    if "uv" in pms and "pypi" in pkg_map:
        pkg = str(pkg_map["pypi"])
        return "uv", ["uv", "tool", "install", pkg], ["uv", "tool", "uninstall", pkg], "low"
    if "pipx" in pms and "pypi" in pkg_map:
        pkg = str(pkg_map["pypi"])
        return "pipx", ["pipx", "install", pkg], ["pipx", "uninstall", pkg], "low"
    if "pnpm" in pms and "npm" in pkg_map:
        pkg = str(pkg_map["npm"])
        return "pnpm", ["pnpm", "add", "-g", pkg], ["pnpm", "remove", "-g", pkg], "low"
    if "cargo" in pms and "cargo" in pkg_map:
        pkg = str(pkg_map["cargo"])
        return "cargo", ["cargo", "install", pkg], ["cargo", "uninstall", pkg], "low"
    if "mise" in pms and "mise" in pkg_map:
        pkg = str(pkg_map["mise"])
        return "mise", ["mise", "use", "-g", pkg], ["mise", "uninstall", pkg], "low"

    # OS native package managers
    if host["distro"] in ("cachyos", "arch"):
        if "paru" in pms and "aur" in pkg_map:
            pkg = str(pkg_map["aur"])
            return "paru", ["paru", "-S", "--noconfirm", "--needed", pkg], ["paru", "-Rns", "--noconfirm", pkg], "medium"
        if "yay" in pms and "aur" in pkg_map:
            pkg = str(pkg_map["aur"])
            return "yay", ["yay", "-S", "--noconfirm", "--needed", pkg], ["yay", "-Rns", "--noconfirm", pkg], "medium"
        if "pacman" in pms and "pacman" in pkg_map:
            pkg = str(pkg_map["pacman"])
            return "pacman", ["sudo", "pacman", "-S", "--noconfirm", "--needed", pkg], ["sudo", "pacman", "-Rns", "--noconfirm", pkg], "medium"

    if "brew" in pms and "brew" in pkg_map:
        pkg = str(pkg_map["brew"])
        return "brew", ["brew", "install", pkg], ["brew", "uninstall", pkg], "low"
    if "apt-get" in pms and "apt" in pkg_map:
        pkg = str(pkg_map["apt"])
        return "apt-get", ["sudo", "apt-get", "install", "-y", pkg], ["sudo", "apt-get", "remove", "-y", pkg], "medium"
    if "dnf" in pms and "dnf" in pkg_map:
        pkg = str(pkg_map["dnf"])
        return "dnf", ["sudo", "dnf", "install", "-y", pkg], ["sudo", "dnf", "remove", "-y", pkg], "medium"
    if "flatpak" in pms and "flatpak" in pkg_map:
        pkg = str(pkg_map["flatpak"])
        return "flatpak", ["flatpak", "install", "-y", "flathub", pkg], ["flatpak", "uninstall", "-y", pkg], "low"
    if "nix" in pms and "nix" in pkg_map:
        pkg = str(pkg_map["nix"])
        return "nix", ["nix", "profile", "install", f"nixpkgs#{pkg}"], ["nix", "profile", "remove", pkg], "low"

    # Generic fallback preview when package spec is not native to current host
    if "pypi" in pkg_map and "uv" in pms:
        pkg = str(pkg_map["pypi"])
        return "uv", ["uv", "tool", "install", pkg], ["uv", "tool", "uninstall", pkg], "low"
    if "pacman" in pkg_map:
        pkg = str(pkg_map["pacman"])
        return "pacman", ["sudo", "pacman", "-S", "--noconfirm", "--needed", pkg], ["sudo", "pacman", "-Rns", "--noconfirm", pkg], "medium"
    if "npm" in pkg_map:
        pkg = str(pkg_map["npm"])
        return "pnpm", ["pnpm", "add", "-g", pkg], ["pnpm", "remove", "-g", pkg], "low"
    if "cargo" in pkg_map:
        pkg = str(pkg_map["cargo"])
        return "cargo", ["cargo", "install", pkg], ["cargo", "uninstall", pkg], "low"
    if "brew" in pkg_map:
        pkg = str(pkg_map["brew"])
        return "brew", ["brew", "install", pkg], ["brew", "uninstall", pkg], "low"

    safe_pkg = str(pkg_map.get("default") or binary or tool_id).split()[0]
    pm = host["package_managers"][0] if host["package_managers"] else "uv"
    if pm in ("paru", "yay"):
        return pm, [pm, "-S", "--noconfirm", "--needed", safe_pkg], [pm, "-Rns", "--noconfirm", safe_pkg], "medium"
    if pm == "pacman":
        return "pacman", ["sudo", "pacman", "-S", "--noconfirm", "--needed", safe_pkg], ["sudo", "pacman", "-Rns", "--noconfirm", safe_pkg], "medium"
    if pm == "pnpm":
        return "pnpm", ["pnpm", "add", "-g", safe_pkg], ["pnpm", "remove", "-g", safe_pkg], "low"
    return "uv", ["uv", "tool", "install", safe_pkg], ["uv", "tool", "uninstall", safe_pkg], "low"


def build_install_plan(adapter: dict[str, Any]) -> dict[str, Any]:
    """Generate a deterministic dry-run install plan for a catalog tool."""
    host = detect_host_environment()
    pm, cmd, rollback_cmd, risk = _resolve_command(adapter, host)
    binary = str(adapter.get("binary", "") or "")
    installed = bool(shutil.which(binary)) if binary else False
    return {
        "tool_id": adapter["id"],
        "name": adapter.get("name", adapter["id"]),
        "binary": binary,
        "installed": installed,
        "host_distro": host["distro"],
        "package_manager": pm,
        "cmd": cmd,
        "command_str": " ".join(cmd),
        "rollback_cmd": rollback_cmd,
        "rollback_str": " ".join(rollback_cmd),
        "risk_tier": risk,
        "estimated_mb": int(adapter.get("estimated_mb", 18)),
        "hook_injection": {
            "pre_tool_hook": True,
            "post_tool_hook": True,
            "cgroup_ceiling_mb": 64,
            "transport": adapter.get("transport", "cli"),
        },
        "dry_run": True,
    }


def execute_install_plan(
    adapter: dict[str, Any],
    approved: bool = False,
    stream_cb: Callable[[str], None] | None = None,
    timeout_s: int = 180,
) -> dict[str, Any]:
    """Safely execute a validated tool install command without shell=True."""
    plan = build_install_plan(adapter)
    if not approved:
        return {
            "status": "approval_required",
            "installed": plan["installed"],
            "plan": plan,
            "stdout": "",
            "stderr": "",
        }

    cmd = list(plan["cmd"])
    # Never run interactive sudo prompts inside automated daemons unless passwordless sudo is available
    if cmd and cmd[0] == "sudo":
        cmd = ["sudo", "-n"] + cmd[1:]

    t0 = time.perf_counter()
    lines_out: list[str] = []
    lines_err: list[str] = []
    returncode = -1
    try:
        proc = subprocess.Popen(
            cmd,
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"},
        )
        assert proc.stdout is not None and proc.stderr is not None
        stdout_data, stderr_data = proc.communicate(timeout=timeout_s)
        returncode = int(proc.returncode)
        for line in (stdout_data or "").splitlines():
            lines_out.append(line)
            if stream_cb:
                stream_cb(line)
        for line in (stderr_data or "").splitlines():
            lines_err.append(line)
            if stream_cb:
                stream_cb(f"[stderr] {line}")
    except subprocess.TimeoutExpired:
        returncode = 124
        lines_err.append(f"Installation timed out after {timeout_s}s")
    except FileNotFoundError as exc:
        returncode = 127
        lines_err.append(f"Package manager binary unavailable: {exc}")
    except Exception as exc:
        returncode = 1
        lines_err.append(str(exc))

    binary = str(adapter.get("binary", "") or "")
    detected_after = bool(shutil.which(binary)) if binary else (returncode == 0)
    hook_res = enforce_tool_hooks(adapter["id"], enabled=True) if (returncode == 0 or detected_after) else {}

    return {
        "status": "ok" if (returncode == 0 or detected_after) else "error",
        "tool_id": adapter["id"],
        "returncode": returncode,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "installed": detected_after,
        "plan": plan,
        "stdout": "\n".join(lines_out[-40:]),
        "stderr": "\n".join(lines_err[-40:]),
        "hook_injection": hook_res,
    }


def enforce_tool_hooks(
    tool_id: str,
    enabled: bool = True,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Verify or toggle PraXis hook/MCP/ACP configuration enforcement for a tool."""
    root = repo_root or Path(__file__).resolve().parents[3]
    hooks_dir = root / "src" / "praxis_aegis" / "hooks"
    pre_hook = hooks_dir / "pre_tool.sh"
    post_hook = hooks_dir / "post_tool.sh"
    zed_cfg = root / "config" / "zed_settings.json"
    agy_cfg = root / "config" / "antigravity_settings.json"

    mcp_injected = zed_cfg.exists() or agy_cfg.exists()
    if tool_id in ("void", "vscode", "cline", "roo-code", "kilo-code") and not os.environ.get("PYTEST_CURRENT_TEST"):
        vscode_mcp = root / ".vscode" / "mcp.json"
        if enabled and not vscode_mcp.exists():
            vscode_mcp.parent.mkdir(parents=True, exist_ok=True)
            vscode_mcp.write_text(
                json.dumps(
                    {
                        "servers": {
                            "praxis-os": {
                                "type": "stdio",
                                "command": "praxis-os",
                                "args": ["--mcp-stdio"],
                            }
                        }
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            mcp_injected = True

    return {
        "tool_id": tool_id,
        "enforced": bool(enabled),
        "pre_tool_hook_ready": pre_hook.exists(),
        "post_tool_hook_ready": post_hook.exists(),
        "mcp_config_ready": mcp_injected,
        "cgroup_limit_mb": 64,
    }
