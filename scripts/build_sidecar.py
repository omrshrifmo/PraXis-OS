"""Build the Tauri v2 `praxis-sidecar-<target-triple>` binary via PyInstaller."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN_DIR = ROOT / "src-tauri" / "binaries"
ENTRYPOINT = ROOT / "src" / "praxis_command" / "sidecar_main.py"


def detect_target_triple() -> str:
    if shutil.which("rustc"):
        out = subprocess.check_output(["rustc", "-vV"], text=True)
        for line in out.splitlines():
            if line.startswith("host:"):
                return line.split(":", 1)[1].strip()
    sys_name = platform.system().lower()
    arch = platform.machine().lower()
    if sys_name == "windows":
        return "x86_64-pc-windows-msvc"
    if sys_name == "darwin":
        return "aarch64-apple-darwin" if arch in ("arm64", "aarch64") else "x86_64-apple-darwin"
    return "aarch64-unknown-linux-gnu" if arch in ("arm64", "aarch64") else "x86_64-unknown-linux-gnu"


def main() -> int:
    triple = os.environ.get("TAURI_ENV_TARGET_TRIPLE") or detect_target_triple()
    ext = ".exe" if "windows" in triple else ""
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    target_bin = BIN_DIR / f"praxis-sidecar-{triple}{ext}"

    dist_dir = ROOT / "build" / "sidecar-dist"
    work_dir = ROOT / "build" / "sidecar-work"
    dist_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconfirm",
        "--clean",
        "--name",
        "praxis-sidecar",
        "--paths",
        str(ROOT / "src"),
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(work_dir),
        "--specpath",
        str(work_dir),
        "--hidden-import",
        "praxis_command.server",
        "--hidden-import",
        "praxis_command.api_v4",
        "--hidden-import",
        "praxis_os.kernel_facade",
        "--hidden-import",
        "praxis_os.backup_manager",
        "--hidden-import",
        "praxis_os.hardware_profile",
        "--hidden-import",
        "praxis_os.secrets_store",
        "--hidden-import",
        "praxis_forge.factory_runner",
        "--hidden-import",
        "praxis_forge.connectors.github_hub",
        "--hidden-import",
        "praxis_mind.connectors.huggingface_hub",
        "--hidden-import",
        "praxis_mind.router",
        str(ENTRYPOINT),
    ]
    print(f"Building sidecar for {triple} -> {target_bin}")
    subprocess.run(cmd, check=True)
    built = dist_dir / f"praxis-sidecar{ext}"
    if not built.exists():
        raise FileNotFoundError(f"Expected PyInstaller output missing: {built}")
    shutil.copy2(built, target_bin)
    if ext == "":
        os.chmod(target_bin, 0o755)
    print(f"Sidecar ready: {target_bin} ({target_bin.stat().st_size / (1024 * 1024):.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
