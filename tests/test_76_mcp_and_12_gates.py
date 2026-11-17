"""
PraXis OS Master Self-Test Suite
Target: <100ms per test, all pass with exit code 0.
"""
from __future__ import annotations
import os
import sys
import subprocess
from pathlib import Path
import pytest

PRAXIS_ROOT = Path("/home/omrshrifmo/PraXis-OS")
sys.path.insert(0, str(PRAXIS_ROOT / "src"))


class TestFoundationStructure:
    def test_directory_structure(self):
        """Verify all architectural directories exist."""
        required_dirs = [
            "src/praxis_os",
            "src/praxis_mind",
            "src/praxis_forge",
            "src/praxis_sentinel",
            "src/praxis_aegis",
            "src/praxis_genesis",
            "src/praxis_silicon",
            "src/praxis_command/desktop",
            "src/praxis_command/mobile",
            "src/praxis_command/web_suite",
            "assets/brand",
            "config/systemd",
            "tests",
        ]
        for d in required_dirs:
            p = PRAXIS_ROOT / d
            assert p.exists() and p.is_dir(), f"Missing directory: {d}"

    def test_brand_assets_and_tokens(self):
        """Verify brand SVG assets and CSS design tokens."""
        for f in ["assets/brand/praxis-logo.svg", "assets/brand/praxis-icon.svg", "assets/brand/praxis-theme.css"]:
            p = PRAXIS_ROOT / f
            assert p.exists() and p.is_file(), f"Missing brand asset: {f}"

        css = (PRAXIS_ROOT / "assets/brand/praxis-theme.css").read_text(encoding="utf-8")
        assert "--praxis-void-black" in css and "#090A0F" in css
        assert "--praxis-electric-cyan" in css and "#00F0FF" in css

    def test_core_constitution_and_specs(self):
        """Verify AGENTS.md, MISSION.yaml, README.md, pyproject.toml."""
        for f in ["AGENTS.md", "MISSION.yaml", "README.md", "pyproject.toml", "config/bifrost.json"]:
            p = PRAXIS_ROOT / f
            assert p.exists() and p.is_file(), f"Missing core document: {f}"


class TestDatabaseKernel:
    def test_16_wal_tables(self):
        """Verify all 16 tables exist in SQLite WAL spine."""
        from praxis_os.db import PraxisDB
        db = PraxisDB("/cache/praxis/praxis_os.db")
        tables = db.list_tables()
        required = [
            "missions",
            "memory_records",
            "world_model_edges",
            "evidence_store",
            "evaluation_metrics",
            "blackboard",
            "strategies",
            "benchmarks",
            "budget_ledger",
            "file_ownership_locks",
            "sop_library",
            "cowork_sessions",
            "dag_workflows",
            "knowledge_base_docs",
            "prompt_templates",
            "telemetry_events",
        ]
        for t in required:
            assert t in tables, f"Missing SQLite table: {t}"

    def test_blackboard_read_write(self):
        """Verify multi-agent shared blackboard operations."""
        from praxis_os.db import PraxisDB
        db = PraxisDB("/cache/praxis/praxis_os.db")
        db.blackboard_write("test_self_check", "value_123", agent_id="pytest")
        val = db.blackboard_read("test_self_check")
        assert val == "value_123"


class TestMCPToolsRegistry:
    def test_76_tools_registered(self):
        """Verify exactly 76 native MCP tools exist."""
        from praxis_os.mcp_server import TOOLS
        assert len(TOOLS) == 76, f"Expected 76 tools, got {len(TOOLS)}"

    def test_tool_schemas_valid(self):
        """Verify every tool has a description and inputSchema."""
        from praxis_os.mcp_server import TOOLS
        for name, tool in TOOLS.items():
            assert "description" in tool, f"Tool {name} missing description"
            assert "inputSchema" in tool, f"Tool {name} missing inputSchema"
            assert tool["inputSchema"].get("type") == "object"

    def test_expansion_tools_exist(self):
        """Verify tools #65-#76 exist."""
        from praxis_os.mcp_server import TOOLS
        new_tools = [
            "kernel_colab_offload",
            "kernel_systemd_daemon",
            "kernel_mobile_bridge",
            "kernel_product_validator",
            "kernel_ml_oracle",
            "kernel_wasm_tauri_build",
            "kernel_hyprland_ipc",
            "kernel_ebpf_trace",
            "kernel_a2a_federation",
            "kernel_revenue_ops",
            "kernel_chaos_monkey",
            "kernel_self_rewrite",
        ]
        for t in new_tools:
            assert t in TOOLS, f"Missing expansion tool: {t}"


class TestForgeGenomesAndEngines:
    def test_22_genomes(self):
        """Verify all 22 subagent genomes are registered."""
        from praxis_forge.genomes import GENOMES
        assert len(GENOMES) == 22, f"Expected 22 genomes, got {len(GENOMES)}"
        for name, data in GENOMES.items():
            assert "role" in data
            assert data.get("max_ram_mb", 0) <= 64

    def test_10_peer_engines(self):
        """Verify 10 peer coding engine adapters are configured."""
        from praxis_forge.peer_engines import PEER_ENGINES
        assert len(PEER_ENGINES) == 10, f"Expected 10 peer engines, got {len(PEER_ENGINES)}"


class TestSentinelProofOfDone:
    def test_12_gates_defined(self):
        """Verify all 12 Gates are implemented."""
        from praxis_sentinel.gates import GATE_DEFINITIONS
        assert len(GATE_DEFINITIONS) == 12, f"Expected 12 gates, got {len(GATE_DEFINITIONS)}"

    def test_brand_voice_linter_english(self):
        """Verify banned English hype words trigger violations."""
        from praxis_sentinel.brand_linter import lint_text
        violations = lint_text("This magic tool is fully hands-off and guaranteed godlike.")
        words = [v["word"].lower() for v in violations]
        assert "magic" in words
        assert "fully hands-off" in words
        assert "guaranteed" in words
        assert "godlike" in words

    def test_brand_voice_linter_arabic(self):
        """Verify Egyptian Arabic dialect copy rules."""
        from praxis_sentinel.brand_linter import lint_text
        violations = lint_text("كبر بيزنسك اليوم", lang="ar")
        assert len(violations) >= 1
        assert violations[0]["word"] == "بيزنسك"


class TestWebSuiteCompliance:
    def test_all_9_html_apps_exist(self):
        """Verify all 9 single-file HTML applications are present."""
        web_dir = PRAXIS_ROOT / "src/praxis_command/web_suite"
        expected = [
            "command_cockpit.html",
            "genesis_portal.html",
            "time_travel.html",
            "interactive_app.html",
            "kb_prompt_studio.html",
            "motion_studio.html",
            "stitch_preview.html",
            "data_sheet.html",
            "whiteboard.html",
        ]
        for app in expected:
            f = web_dir / app
            assert f.exists() and f.is_file(), f"Missing HTML app: {app}"

    def test_html_apps_payload_under_100kb(self):
        """Verify all HTML apps are <= 100 KB."""
        web_dir = PRAXIS_ROOT / "src/praxis_command/web_suite"
        for html_file in web_dir.glob("*.html"):
            size = html_file.stat().st_size
            assert size <= 102400, f"{html_file.name} exceeds 100KB: {size} bytes"

    def test_html_apps_contain_brand_colors(self):
        """Verify HTML apps reference official PraXis colors."""
        web_dir = PRAXIS_ROOT / "src/praxis_command/web_suite"
        for html_file in web_dir.glob("*.html"):
            content = html_file.read_text(encoding="utf-8")
            assert "#090A0F" in content or "#00F0FF" in content, f"{html_file.name} missing PraXis brand color"


class TestSystemdAndAegis:
    def test_systemd_unit_files(self):
        """Verify systemd service unit files exist."""
        for s in ["praxis-command.service", "praxis-aegis.service", "praxis-nightly.service", "praxis-nightly.timer"]:
            p = PRAXIS_ROOT / "config/systemd" / s
            assert p.exists(), f"Missing systemd file: {s}"

    def test_lifecycle_hooks_executable(self):
        """Verify all 5 lifecycle hooks are present and executable."""
        hooks_dir = PRAXIS_ROOT / "src/praxis_aegis/hooks"
        hooks = ["session_start.sh", "prompt_submit.sh", "pre_tool.sh", "post_tool.sh", "stop.sh"]
        for h in hooks:
            p = hooks_dir / h
            assert p.exists(), f"Missing hook: {h}"
            assert os.access(p, os.X_OK), f"Hook not executable: {h}"
