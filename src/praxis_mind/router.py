"""PraXis Mind — Bifrost Multi-Tier Provider Router."""
from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Any

CONFIG_PATH = Path(__file__).parent.parent.parent / "config/bifrost.json"


class BifrostRouter:
    """Manages AI model routing across Tier 0 through Tier 4."""

    def __init__(self, config_path: Path | None = None):
        self.config_path = config_path or CONFIG_PATH
        self.config = self._load_config()

    def _load_config(self) -> dict[str, Any]:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"tiers": {}, "routing": {"mode": "hybrid-smart"}}

    def route_request(self, task: str, requested_tier: int | None = None) -> dict[str, Any]:
        """Determine optimal execution provider and tier."""
        mode = self.config.get("routing", {}).get("mode", "hybrid-smart")

        # Tier 0 tasks: math, discrete reasoning, formal verification, AST queries
        if any(w in task.lower() for w in ["formal", "z3", "deadlock", "smt", "ast", "lint", "telemetry"]):
            return {
                "tier": 0,
                "provider": "z3-local",
                "mode": "non-llm-local",
                "cost_usd": 0.0,
                "reason": "Deterministic local non-LLM engine selected",
            }

        if requested_tier is not None:
            tier_key = str(requested_tier)
            tier_info = self.config.get("tiers", {}).get(tier_key, {})
            return {
                "tier": requested_tier,
                "name": tier_info.get("name", f"Tier {requested_tier}"),
                "mode": mode,
                "cost_usd": 0.0 if requested_tier < 4 else 0.002,
                "reason": f"Explicit tier {requested_tier} requested",
            }

        # Check local Ollama availability for Tier 1
        return {
            "tier": 1,
            "provider": "ollama-qwen1.5b",
            "model": "qwen2.5-coder:1.5b",
            "mode": mode,
            "cost_usd": 0.0,
            "reason": "Default low-latency local LLM routing",
        }

    def get_tier_status(self) -> dict[str, Any]:
        """Return status for all 5 tiers."""
        tiers = self.config.get("tiers", {})
        status = {}
        for tier_num, info in tiers.items():
            status[f"tier_{tier_num}"] = {
                "name": info.get("name"),
                "provider_count": len(info.get("providers", [])),
            }
        return status
