"""PraXis Forge — Unified Software Builder & Product Synthesis Interface.
Provides unified dispatch across ProductSynthesizer, cross-OS compilation (Zig, WASM, APE),
and multi-tier model synthesis.
"""
from __future__ import annotations

from typing import Any

from praxis_forge.builders import build_ape, build_wasm, build_zig
from praxis_forge.product_builder import ProductSynthesizer
from praxis_mind.router import BifrostRouter
from praxis_os.db import PraxisDB


def build_product(
    mission_id: str,
    objective: str,
    preset: str | None = None,
    db: PraxisDB | None = None,
) -> dict[str, Any]:
    """Autonomous product synthesis entry point."""
    synthesizer = ProductSynthesizer(db=db)
    return synthesizer.synthesize_product(mission_id=mission_id, objective=objective, preset=preset)


def generate_dynamic_schema(intent: str, preset: str | None = None) -> dict[str, Any]:
    """Dynamically generate domain schema, entities, invariants, and API endpoints."""
    router = BifrostRouter()
    return router.generate_dynamic_schema(intent=intent, preset=preset)


__all__ = [
    "ProductSynthesizer",
    "build_product",
    "build_zig",
    "build_wasm",
    "build_ape",
    "generate_dynamic_schema",
]
