"""Hardware Profiler & Adaptive Runtime Profiles for Old / Low-Spec PCs (PraXis OS v5.0).

Auto-detects CPU cores/architecture, total & available RAM, swap, GPU/VRAM, and
free disk space, selecting `ultra_lite`, `balanced`, or `full` so PraXis runs
smoothly even on 4-8 GB RAM dual-core PCs without GPU or swap thrashing.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

from praxis_os.db import PraxisDB

PROFILE_SPECS: dict[str, dict[str, Any]] = {
    "ultra_lite": {
        "id": "ultra_lite",
        "label": "Ultra-Lite (Old / <=8 GB PC)",
        "daemon_ram_target_mb": 40,
        "max_parallel_workers": 2,
        "disable_heavy_effects": True,
        "prefer_cloud_ai": True,
        "max_local_model_gb": 2.5,
        "recommended_quant": "Q4_K_M (1B-3B)",
        "tray_sleep_enabled": True,
    },
    "balanced": {
        "id": "balanced",
        "label": "Balanced (8-16 GB PC)",
        "daemon_ram_target_mb": 48,
        "max_parallel_workers": 4,
        "disable_heavy_effects": False,
        "prefer_cloud_ai": False,
        "max_local_model_gb": 5.5,
        "recommended_quant": "Q4_K_M (7B)",
        "tray_sleep_enabled": True,
    },
    "full": {
        "id": "full",
        "label": "Full Workstation (>=16 GB / GPU)",
        "daemon_ram_target_mb": 64,
        "max_parallel_workers": 8,
        "disable_heavy_effects": False,
        "prefer_cloud_ai": False,
        "max_local_model_gb": 16.0,
        "recommended_quant": "Q5_K_M / Q8_0 (14B+)",
        "tray_sleep_enabled": True,
    },
}


def _read_linux_meminfo() -> tuple[float, float, float]:
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return 8.0, 4.0, 0.0
    vals: dict[str, int] = {}
    for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split(":")
        if len(parts) == 2:
            num = parts[1].strip().split()[0]
            if num.isdigit():
                vals[parts[0]] = int(num)
    total_gb = round(vals.get("MemTotal", 8_000_000) / (1024 * 1024), 2)
    avail_gb = round(vals.get("MemAvailable", vals.get("MemFree", 4_000_000)) / (1024 * 1024), 2)
    swap_gb = round(vals.get("SwapTotal", 0) / (1024 * 1024), 2)
    return total_gb, avail_gb, swap_gb


def _detect_gpu() -> dict[str, Any]:
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                text=True,
                timeout=1.5,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out:
                first = out.splitlines()[0].split(",")
                name = first[0].strip()
                vram_gb = round(float(first[1].strip()) / 1024.0, 2) if len(first) > 1 else 0.0
                return {"has_gpu": True, "vendor": "nvidia", "name": name, "vram_gb": vram_gb}
        except Exception:
            pass
    if shutil.which("rocm-smi"):
        return {"has_gpu": True, "vendor": "amd_rocm", "name": "AMD ROCm GPU", "vram_gb": 4.0}
    return {"has_gpu": False, "vendor": "none", "name": "Integrated / CPU Only", "vram_gb": 0.0}


def detect_hardware() -> dict[str, Any]:
    """Detect host CPU, RAM, swap, GPU/VRAM, and free disk space."""
    total_gb, avail_gb, swap_gb = _read_linux_meminfo()
    cpu_cores = os.cpu_count() or 2
    gpu = _detect_gpu()
    disk = shutil.disk_usage(Path.home())
    free_disk_gb = round(disk.free / (1024**3), 2)

    if total_gb <= 8.5 or (not gpu["has_gpu"] and cpu_cores <= 4 and total_gb < 12.0):
        recommended = "ultra_lite"
    elif total_gb >= 15.5 and (gpu["has_gpu"] or cpu_cores >= 8):
        recommended = "full"
    else:
        recommended = "balanced"

    return {
        "os": platform.system().lower(),
        "arch": platform.machine(),
        "cpu_cores": cpu_cores,
        "ram_total_gb": total_gb,
        "ram_available_gb": avail_gb,
        "swap_total_gb": swap_gb,
        "free_disk_gb": free_disk_gb,
        "gpu": gpu,
        "recommended_profile": recommended,
    }


def get_runtime_profile(db: PraxisDB | None = None) -> dict[str, Any]:
    """Return hardware detection plus active adaptive runtime profile."""
    database = db or PraxisDB()
    hw = detect_hardware()
    saved = database.get_setting("runtime_profile")
    active_id = saved if saved in PROFILE_SPECS else hw["recommended_profile"]
    return {
        "active_profile": active_id,
        "spec": PROFILE_SPECS[active_id],
        "available_profiles": list(PROFILE_SPECS.values()),
        "hardware": hw,
    }


def set_runtime_profile(profile_id: str, db: PraxisDB | None = None) -> dict[str, Any]:
    """Persist user-selected runtime profile (`ultra_lite`, `balanced`, `full`)."""
    if profile_id not in PROFILE_SPECS:
        return {"ok": False, "error": f"Unknown runtime profile: {profile_id}"}
    database = db or PraxisDB()
    database.set_setting("runtime_profile", profile_id)
    return {"ok": True, **get_runtime_profile(db=database)}
