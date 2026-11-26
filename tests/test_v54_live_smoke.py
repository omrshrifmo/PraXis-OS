"""PraXis OS v5.4.0 Live Non-Mocked Synthesis Smoke Benchmark."""
from __future__ import annotations

import os
import socket
from pathlib import Path

import pytest


def _has_live_provider() -> bool:
    for env_key in (
        "GEMINI_API_KEY",
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
        "GROQ_API_KEY",
        "MISTRAL_API_KEY",
        "OPENROUTER_API_KEY",
    ):
        if os.environ.get(env_key, "").strip():
            return True
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.5):
            return True
    except OSError:
        return False


@pytest.mark.live_llm
def test_live_non_mocked_factory_synthesis(tmp_path: Path) -> None:
    """Run an end-to-end FactoryRunner build + test verification when a live LLM is reachable."""
    if not _has_live_provider():
        pytest.skip("No live LLM API key or local Ollama (127.0.0.1:11434) reachable")

    from praxis_forge.factory_runner import ProductSynthesizer
    from praxis_os.db import PraxisDB

    db = PraxisDB(path=str(tmp_path / "live_smoke.db"))
    synth = ProductSynthesizer(db=db)
    res = synth.synthesize_product(
        mission_id="v54_live_smoke",
        objective="Build a minimal Orderix tax calculator module with pytest verification",
        preset="orderix",
    )
    assert res["success"] is True
    assert Path(res["workspace_dir"]).is_dir()
