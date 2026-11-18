#!/usr/bin/env python3
"""PraXis OS — Unified Genius Swarm Entrypoint.
Coordinates high-level intelligence and multi-agent synthesis across PraXis Mind,
PraXis Forge, and PraXis Sentinel.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from praxis_forge.builder import build_product
from praxis_mind.router import BifrostRouter
from praxis_os.db import PraxisDB
from swarm_orchestrator import SwarmOrchestrator


class UnifiedGeniusSwarm:
    """High-level intelligent multi-agent coordinator."""

    def __init__(self, repo_root: str = "/home/omrshrifmo/PraXis-OS"):
        self.repo_root = Path(repo_root)
        self.router = BifrostRouter()
        self.db = PraxisDB()
        self.orchestrator = SwarmOrchestrator(repo_root=repo_root)

    def solve(self, intent: str, preset: str | None = None) -> dict[str, Any]:
        """Execute full swarm synthesis and verification pipeline."""
        schema_info = self.router.generate_dynamic_schema(intent, preset)
        swarm_res = self.orchestrator.execute_swarm(task=intent)

        # Commission product synthesis if requested
        product_res = build_product(
            mission_id=f"swarm_{int(swarm_res['certificate']['timestamp'])}",
            objective=intent,
            preset=preset or schema_info.get("preset"),
            db=self.db,
        )

        return {
            "intent": intent,
            "preset": schema_info.get("preset"),
            "schema": schema_info,
            "swarm": swarm_res,
            "product": product_res,
            "status": "COMPLETED",
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="PraXis Unified Genius Swarm")
    parser.add_argument("intent", nargs="?", default="Synthesize and verify software architecture", help="Mission intent")
    parser.add_argument("--preset", default=None, help="Domain preset")
    args = parser.parse_args()

    swarm = UnifiedGeniusSwarm()
    res = swarm.solve(args.intent, args.preset)
    print(f"Genius Swarm Completed: {res['status']} | Product: {res['product'].get('workspace_name')}")


if __name__ == "__main__":
    main()
