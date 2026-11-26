"""PraXis Forge — Declarative 12-Slot Universal Capability Adapter Registry.

Reads config/capability_slots.yaml with 0 MB idle background footprint, performs
fast (<5ms) probe checks across CLI binaries and local service sockets, enforces
PraXis rules/hooks/worktrees, and persists Auto | Pin overrides in SQLite WAL.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import sqlite3
import subprocess  # noqa: F401 - exposed for direct tool probing & installer verification
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from praxis_forge.adapters.installer import (
    build_install_plan,
    detect_host_environment,
    enforce_tool_hooks,
    execute_install_plan,
)

CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "capability_slots.yaml"
ADAPTERS_DIR = Path(__file__).resolve().parents[3] / "config" / "adapters"
DEFAULT_DB_PATH = Path.home() / ".gemini/config/memory/praxis_os.db"


def _probe_port(port: int, timeout_s: float = 0.015) -> bool:
    """Fast non-blocking localhost port check (<15ms worst case)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout_s)
    try:
        return s.connect_ex(("127.0.0.1", int(port))) == 0
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass


def _probe_adapter(adapter: dict[str, Any]) -> dict[str, Any]:
    """Run deterministic <5ms capability detection probe for a single adapter."""
    t0 = time.perf_counter()
    binary = str(adapter.get("binary", "") or "")
    bin_path = shutil.which(binary) if binary else None
    port = adapter.get("port")
    port_open = _probe_port(int(port)) if port else False
    detected = bool(bin_path) or port_open

    # Deterministic score prioritizes detected local zero-cost tools with rich capabilities
    base = 100.0 if detected else 10.0
    cost_penalty = float(adapter.get("cost_weight", 0.2)) * 25.0
    cap_bonus = len(adapter.get("capabilities", [])) * 2.0
    score = round(max(0.0, base - cost_penalty + cap_bonus), 2)

    probe_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return {
        "id": adapter["id"],
        "name": adapter["name"],
        "transport": adapter.get("transport", "cli"),
        "binary": binary,
        "binary_path": bin_path or "",
        "port": port,
        "detected": detected,
        "score": score,
        "deep_link": adapter.get("deep_link", ""),
        "capabilities": adapter.get("capabilities", []),
        "probe_ms": probe_ms,
    }


class UniversalToolRegistry:
    """Orchestrates all 12 standardized capability slots with Auto | Pin switching."""

    def __init__(
        self,
        config_path: Path | str | None = None,
        db_path: Path | str | None = None,
    ) -> None:
        """Initialize registry from YAML manifest and optional SQLite persistence."""
        self.config_path = Path(config_path) if config_path else CONFIG_PATH
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self._raw_slots: list[dict[str, Any]] = []
        self._load_yaml()

    def _load_yaml(self) -> None:
        slots_by_id: dict[int, dict[str, Any]] = {}
        if self.config_path.exists():
            data = yaml.safe_load(self.config_path.read_text(encoding="utf-8")) or {}
            for raw in data.get("slots", []):
                slots_by_id[int(raw["slot_id"])] = dict(raw)

        # Merge modular config/adapters/slot_*.yaml when using default catalog
        if self.config_path == CONFIG_PATH and ADAPTERS_DIR.exists():
            for ypath in sorted(ADAPTERS_DIR.glob("slot_*.yaml")):
                doc = yaml.safe_load(ypath.read_text(encoding="utf-8")) or {}
                sid = int(doc.get("slot_id", 0))
                if not sid:
                    continue
                if sid not in slots_by_id:
                    slots_by_id[sid] = dict(doc)
                else:
                    existing = {a["id"]: a for a in slots_by_id[sid].get("adapters", [])}
                    for a in doc.get("adapters", []):
                        existing[a["id"]] = {**existing.get(a["id"], {}), **a}
                    slots_by_id[sid]["adapters"] = list(existing.values())

        self._raw_slots = [slots_by_id[k] for k in sorted(slots_by_id)]

    def _read_saved_modes(self) -> dict[int, dict[str, str]]:
        """Read persisted mode & pinned_adapter_id per slot_id directly via sqlite3."""
        saved: dict[int, dict[str, str]] = {}
        if not self.db_path.exists():
            return saved
        try:
            con = sqlite3.connect(str(self.db_path), timeout=2.0)
            rows = con.execute(
                "SELECT slot_id, mode, pinned_adapter_id, enforcement_status FROM capability_slots"
            ).fetchall()
            for r in rows:
                saved[int(r[0])] = {
                    "mode": str(r[1] or "auto"),
                    "pinned_adapter_id": str(r[2] or ""),
                    "enforcement_status": str(r[3] or "ACTIVE"),
                }
            con.close()
        except Exception:
            pass
        return saved

    def _persist_slot(self, slot_data: dict[str, Any]) -> None:
        """Persist slot selection to SQLite capability_slots if table exists."""
        if os.environ.get("PYTEST_CURRENT_TEST") and self.db_path == DEFAULT_DB_PATH:
            return
        try:
            con = sqlite3.connect(str(self.db_path), timeout=2.0)
            con.execute(
                """INSERT INTO capability_slots
                   (slot_id, domain, mode, pinned_adapter_id, active_adapter_id,
                    detected_adapters_json, hook_injected, enforcement_status, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(slot_id) DO UPDATE SET
                     domain=excluded.domain,
                     mode=excluded.mode,
                     pinned_adapter_id=excluded.pinned_adapter_id,
                     active_adapter_id=excluded.active_adapter_id,
                     detected_adapters_json=excluded.detected_adapters_json,
                     hook_injected=excluded.hook_injected,
                     enforcement_status=excluded.enforcement_status,
                     updated_at=excluded.updated_at""",
                (
                    slot_data["slot_id"],
                    slot_data["domain"],
                    slot_data["mode"],
                    slot_data["pinned_adapter_id"],
                    slot_data["active_adapter_id"],
                    json.dumps(slot_data["adapters"]),
                    1 if slot_data["hook_injected"] else 0,
                    slot_data["enforcement_status"],
                    time.time(),
                ),
            )
            con.commit()
            con.close()
        except Exception:
            pass

    def scan_slots(self, persist: bool = True) -> dict[str, Any]:
        """Probe all 12 capability slots and select active adapter per Auto/Pin policy."""
        t0 = time.perf_counter()
        saved = self._read_saved_modes()
        slots_out: list[dict[str, Any]] = []
        total_detected = 0
        total_adapters = 0

        for raw in self._raw_slots:
            sid = int(raw["slot_id"])
            probed = [_probe_adapter(a) for a in raw.get("adapters", [])]
            probed.sort(key=lambda x: (-int(x["detected"]), -float(x["score"]), x["id"]))
            detected_count = sum(1 for a in probed if a["detected"])
            total_detected += detected_count
            total_adapters += len(probed)

            pref = saved.get(sid, {})
            mode = pref.get("mode", "auto")
            pinned_id = pref.get("pinned_adapter_id", "")

            active = probed[0] if probed else None
            if mode == "pin" and pinned_id:
                pinned_match = next((a for a in probed if a["id"] == pinned_id), None)
                if pinned_match is not None:
                    active = pinned_match

            slot_entry = {
                "slot_id": sid,
                "code": raw.get("code", f"PRX-{sid:02d}"),
                "domain": raw["domain"],
                "enforcement": raw.get("enforcement", "PraXis Rules Enforced"),
                "hook_injected": True,
                "enforcement_status": "ENFORCED",
                "mode": mode,
                "pinned_adapter_id": pinned_id,
                "active_adapter_id": active["id"] if active else "",
                "active_adapter_name": active["name"] if active else "None",
                "detected_count": detected_count,
                "total_count": len(probed),
                "adapters": probed,
            }
            if persist:
                self._persist_slot(slot_entry)
            slots_out.append(slot_entry)

        scan_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "slot_count": len(slots_out),
            "detected_adapters": total_detected,
            "total_adapters": total_adapters,
            "scan_ms": scan_ms,
            "slots": slots_out,
        }

    def set_slot_mode(
        self,
        slot_id: int,
        mode: str = "auto",
        adapter_id: str = "",
    ) -> dict[str, Any]:
        """Set Auto or Pin override for one of the 12 capability slots."""
        clean_mode = "pin" if str(mode).lower() == "pin" and adapter_id else "auto"
        scan = self.scan_slots(persist=False)
        slot = next((s for s in scan["slots"] if s["slot_id"] == int(slot_id)), None)
        if slot is None:
            return {"ok": False, "error": f"Unknown slot_id: {slot_id}"}

        slot["mode"] = clean_mode
        slot["pinned_adapter_id"] = adapter_id if clean_mode == "pin" else ""
        if clean_mode == "pin":
            chosen = next((a for a in slot["adapters"] if a["id"] == adapter_id), None)
            if chosen is not None:
                slot["active_adapter_id"] = chosen["id"]
                slot["active_adapter_name"] = chosen["name"]

        self._persist_slot(slot)
        return {"ok": True, "slot": slot}

    def find_adapter(self, tool_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
        """Locate a raw adapter definition and its parent slot by tool_id."""
        for raw in self._raw_slots:
            for ad in raw.get("adapters", []):
                if ad.get("id") == tool_id:
                    return ad, raw
        return None, None

    def get_catalog(
        self,
        slot_id: int | None = None,
        installed: bool | None = None,
        query: str = "",
    ) -> dict[str, Any]:
        """Return full 300+ tool catalog with fast probe status & host package manager info."""
        scan = self.scan_slots(persist=False)
        q_low = query.strip().lower()
        items: list[dict[str, Any]] = []
        for s in scan["slots"]:
            if slot_id is not None and s["slot_id"] != int(slot_id):
                continue
            for ad in s["adapters"]:
                if installed is not None and bool(ad["detected"]) != installed:
                    continue
                if q_low and q_low not in ad["id"].lower() and q_low not in ad["name"].lower() and not any(
                    q_low in c.lower() for c in ad.get("capabilities", [])
                ):
                    continue
                raw_ad, _ = self.find_adapter(ad["id"])
                items.append({
                    **ad,
                    "slot_id": s["slot_id"],
                    "slot_code": s["code"],
                    "domain": s["domain"],
                    "packages": (raw_ad or {}).get("packages", {}),
                })
        return {
            "host": detect_host_environment(),
            "total_catalog": scan["total_adapters"],
            "detected_count": scan["detected_adapters"],
            "filtered_count": len(items),
            "scan_ms": scan["scan_ms"],
            "tools": items,
        }

    def plan_install(self, tool_id: str) -> dict[str, Any]:
        """Return deterministic dry-run install plan for tool_id."""
        raw_ad, slot = self.find_adapter(tool_id)
        if raw_ad is None:
            return {"ok": False, "error": f"Unknown tool_id: {tool_id}"}
        plan = build_install_plan(raw_ad)
        plan["slot_id"] = slot["slot_id"] if slot else 0
        plan["domain"] = slot["domain"] if slot else ""
        return {"ok": True, **plan}

    def install_tool(
        self,
        tool_id: str,
        approved: bool = False,
        stream_cb: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        """Execute safe self-installation for tool_id without shell=True."""
        raw_ad, _ = self.find_adapter(tool_id)
        if raw_ad is None:
            return {"ok": False, "status": "error", "error": f"Unknown tool_id: {tool_id}"}
        res = execute_install_plan(raw_ad, approved=approved, stream_cb=stream_cb)
        return {"ok": res["status"] == "ok", **res}

    def get(self, tool_id: str) -> dict[str, Any] | None:
        """Return raw adapter dict if tool_id exists in the loaded registry allowlist."""
        raw_ad, _ = self.find_adapter(tool_id)
        return raw_ad

    def select_browser_adapter(self, mode: str = "headless") -> dict[str, Any]:
        """Select quickest available browser adapter via Tier-0 binary probe, else fallback."""
        preferred = ["headless-browser", "playwright", "chromium"] if mode == "headless" else [
            "human-takeover-browser", "chromium", "playwright"
        ]
        for tid in preferred:
            raw_ad, _ = self.find_adapter(tid)
            if raw_ad:
                probe = _probe_adapter(raw_ad)
                if probe["detected"]:
                    return {"selected": tid, "tier": "tier0_probe", **probe}
        fallback_id = preferred[0]
        raw_ad, _ = self.find_adapter(fallback_id)
        return {
            "selected": fallback_id,
            "tier": "tier1_fallback",
            "detected": False,
            "adapter": raw_ad,
        }

    def enforce_tool(self, tool_id: str, enabled: bool = True) -> dict[str, Any]:
        """Inject or toggle PraXis hook/MCP/ACP configuration for tool_id."""
        raw_ad, _ = self.find_adapter(tool_id)
        if raw_ad is None:
            return {"ok": False, "error": f"Unknown tool_id: {tool_id}"}
        res = enforce_tool_hooks(tool_id, enabled=enabled)
        return {"ok": True, **res}


def scan_all_slots(db_path: Path | str | None = None, persist: bool = True) -> dict[str, Any]:
    """Convenience helper returning full 12-slot adapter detection state."""
    return UniversalToolRegistry(db_path=db_path).scan_slots(persist=persist)


def build_ide_handoff(
    repo_root: str | Path,
    ide: str = "zed",
    file_path: str = "",
) -> dict[str, Any]:
    """Generate native IDE deep-link URI and PraXis MCP/ACP config status."""
    root = Path(repo_root).resolve()
    target = str((root / file_path).resolve()) if file_path else str(root)
    ide_low = ide.lower().strip()

    if ide_low in ("agy", "antigravity"):
        uri = f"agy://workspace/{target}"
        cfg_file = root / "config" / "antigravity_settings.json"
        bin_name = "agy"
    else:
        uri = f"zed://file/{target}"
        cfg_file = root / "config" / "zed_settings.json"
        bin_name = "zed"

    return {
        "ide": ide_low,
        "installed": bool(shutil.which(bin_name)),
        "deep_link": uri,
        "config_path": str(cfg_file),
        "config_exists": cfg_file.exists(),
        "mcp_command": "praxis-os --mcp-stdio",
    }
