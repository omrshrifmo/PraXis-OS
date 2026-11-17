"""Cross-OS Build Adapters: Zig, APE (cosmocc), WASM."""
import os
import shutil
import subprocess
from pathlib import Path

ZIG_PATH = shutil.which("zig") or "/home/omrshrifmo/.local/bin/zig"
SCCACHE_DIR = "/cache/praxis/sccache"
ZIG_CACHE_DIR = "/cache/praxis/zig-cache"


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
           f"-O{optimize}", f"--name", Path(output).stem,
           "--cache-dir", ZIG_CACHE_DIR]
    if target != "native":
        cmd += [f"-target", target]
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
