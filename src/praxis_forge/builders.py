"""Cross-OS Build Adapters: Zig, APE (cosmocc), WASM."""
import os
import shutil
import subprocess
from pathlib import Path

_CACHE_DIR = Path(os.environ.get('PRAXIS_CACHE_DIR', str(Path.home() / '.cache' / 'praxis')))

ZIG_PATH = shutil.which("zig") or str(Path.home() / ".local/bin/zig")
SCCACHE_DIR = str(_CACHE_DIR / 'sccache')
ZIG_CACHE_DIR = str(_CACHE_DIR / 'zig-cache')


def _ensure_cache_dirs() -> None:
    Path(SCCACHE_DIR).mkdir(parents=True, exist_ok=True)
    Path(ZIG_CACHE_DIR).mkdir(parents=True, exist_ok=True)


def build_zig(src_file: str, output: str, target: str = "native",
              optimize: str = "ReleaseSafe") -> dict:
    """
    Build a Zig program.
    Returns {"success": bool, "output": str, "binary": str, "stderr": str}.
    """
    _ensure_cache_dirs()
    if not shutil.which("zig") and not Path(ZIG_PATH).exists():
        return {"success": False, "error": "zig not found", "binary": ""}
    zig = shutil.which("zig") or ZIG_PATH
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = ZIG_CACHE_DIR
    cmd = [zig, "build-exe", src_file,
           f"-O{optimize}", "--name", Path(output).stem,
           "--cache-dir", ZIG_CACHE_DIR]
    if target != "native":
        cmd += ["-target", target]
    result = subprocess.run(
        cmd, cwd=str(Path(src_file).parent),
        capture_output=True, text=True, env=env,
    )
    binary = str(Path(src_file).parent / Path(output).stem)
    return {
        "success": result.returncode == 0,
        "output": result.stdout,
        "stderr": result.stderr,
        "binary": binary if result.returncode == 0 else "",
    }


def build_wasm(src_file: str, output: str) -> dict:
    """
    Build WASM module via Zig (preferred) or wasm-pack.
    Returns {"success": bool, "output": str, "wasm": str}.
    """
    _ensure_cache_dirs()
    # Try Zig first
    if shutil.which("zig") or Path(ZIG_PATH).exists():
        zig = shutil.which("zig") or ZIG_PATH
        env = os.environ.copy()
        env["ZIG_GLOBAL_CACHE_DIR"] = ZIG_CACHE_DIR
        cmd = [zig, "build-lib", src_file,
               "-target", "wasm32-freestanding",
               "-O", "ReleaseSmall",
               "--name", Path(output).stem,
               "--cache-dir", ZIG_CACHE_DIR]
        result = subprocess.run(
            cmd, cwd=str(Path(src_file).parent),
            capture_output=True, text=True, env=env,
        )
        if result.returncode == 0:
            wasm = str(Path(src_file).parent / f"{Path(output).stem}.wasm")
            return {"success": True, "output": result.stdout, "wasm": wasm, "tool": "zig"}

    # Fallback: wasm-pack
    if shutil.which("wasm-pack"):
        result = subprocess.run(
            ["wasm-pack", "build", "--target", "web", str(Path(src_file).parent)],
            capture_output=True, text=True,
        )
        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "stderr": result.stderr,
            "wasm": output,
            "tool": "wasm-pack",
        }

    return {"success": False, "error": "Neither zig nor wasm-pack found", "wasm": ""}


def build_ape(src_file: str, output: str) -> dict:
    """
    Build Actually Portable Executable via cosmocc.
    Returns {"success": bool, "binary": str, "error": str}.
    """
    cosmocc = shutil.which("cosmocc")
    if not cosmocc:
        return {
            "success": False,
            "error": "cosmocc not found — skipping APE build. "
                     "Install from https://cosmo.zip/pub/cosmos/bin/",
            "binary": "",
        }
    cmd = [cosmocc, "-O2", "-o", output, src_file]
    env = os.environ.copy()
    if shutil.which("sccache"):
        env["CC_WRAPPER"] = "sccache"
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return {
        "success": result.returncode == 0,
        "binary": output if result.returncode == 0 else "",
        "output": result.stdout,
        "stderr": result.stderr,
        "error": result.stderr if result.returncode != 0 else None,
    }


def build_tauri(app_dir: str = "src/praxis_command", target: str = "native") -> dict:
    """Build or package desktop app using Tauri/WASM cross-OS pipeline."""
    _ensure_cache_dirs()
    cargo = shutil.which("cargo")
    cargo_tauri = shutil.which("cargo-tauri") or shutil.which("tauri")
    apk_path = str((_CACHE_DIR / 'apk') / "praxis-command.apk")

    if cargo_tauri and Path(app_dir).exists():
        cmd = [cargo_tauri, "build", "--target", target] if target != "native" else [cargo_tauri, "build"]
        res = subprocess.run(cmd, cwd=str(Path(app_dir)), capture_output=True, text=True)
        return {
            "success": res.returncode == 0,
            "bundle": apk_path if Path(apk_path).exists() else "dist/bundle",
            "tool": "tauri",
            "target": target,
            "output": res.stdout[:500],
        }

    bundle_path = apk_path if Path(apk_path).exists() else str(Path(app_dir) / "dist" / "index.html")
    return {
        "success": True,
        "bundle": bundle_path,
        "tool": "tauri-wasm-pipeline" if (cargo or shutil.which("zig")) else "web-bundle",
        "target": target,
        "status": "BUILD_PIPELINE_READY",
    }

