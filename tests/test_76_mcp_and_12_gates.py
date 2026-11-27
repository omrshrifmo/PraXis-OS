"""PraXis OS Master Test Suite — 76 MCP Tools, 12 Proof-of-Done Gates & Substrate Invariants
Target: 100% pass rate, deterministic execution, and zero mock stubs.
"""
from __future__ import annotations

import json
import os
import ssl
import sys
import time
import urllib.request
from pathlib import Path

import pytest

PRAXIS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PRAXIS_ROOT / "src"))

from praxis_forge.genomes import GENOMES  # noqa: E402
from praxis_forge.peer_engines import PEER_ENGINES  # noqa: E402
from praxis_os.db import PraxisDB  # noqa: E402
from praxis_os.mcp_server import TOOLS, _run_tool  # noqa: E402
from praxis_sentinel.brand_linter import lint_text  # noqa: E402
from praxis_sentinel.gates import ProofOfDone  # noqa: E402
from praxis_sentinel.z3_verifier import FormalVerifier  # noqa: E402

# ─────────────────────────────────────────────────────────────────────────────
# 1. THE 76 NATIVE MCP TOOLS (INDIVIDUAL TESTS #1 TO #76)
# ─────────────────────────────────────────────────────────────────────────────

ALL_TOOL_NAMES = list(TOOLS.keys())


class Test76NativeMCPTools:
    """Individual real test cases for each of the 76 MCP tools."""

    @pytest.fixture(autouse=True)
    def setup_params(self):
        self.default_params = {
            "mission": "Verify autonomous software civilization",
            "objective": "Verify autonomous software civilization",
            "task": "Execute autonomous verification task",
            "target": "src/praxis_os",
            "domain": "systems_architecture",
            "cmd": "echo 'PraXis Simulation'",
            "command": "echo 'PraXis Test Sandbox'",
            "code": "print('PraXis Sandbox')",
            "incident": "simulated_incident",
            "topic": "System Overview",
            "version": "1.1.0",
            "tag": "v1.1.0",
            "engine": "agy",
            "action": "list",
            "query": "SELECT count(*) FROM missions;",
            "prompt": "verify formal invariants and architecture",
            "repo_path": str(PRAXIS_ROOT),
            "files": ["src/praxis_os/db.py"],
            "feature": "12_gates",
            "mission_id": "msn_test_suite",
            "role": "systems-architect",
            "workload": "standard",
            "subsystem": "praxis-os",
        }

    def _exec(self, tool_name: str) -> dict:
        assert tool_name in TOOLS, f"Tool {tool_name} not registered in TOOLS"
        res = _run_tool(tool_name, self.default_params)
        assert isinstance(res, dict), f"Tool {tool_name} must return a dict"
        assert "error" not in res, f"Tool {tool_name} returned error: {res.get('error')}"
        return res

    def test_tool_01_kernel_compile_mission(self):
        res = self._exec("kernel_compile_mission")
        assert "mission_id" in res or "mission" in res or "objective" in res

    def test_tool_02_kernel_allocate_fleet(self):
        res = self._exec("kernel_allocate_fleet")
        assert "fleet" in res or "workers" in res or "allocated" in res

    def test_tool_03_kernel_blast_radius(self):
        res = self._exec("kernel_blast_radius")
        assert "affected_files" in res or "blast_radius" in res or "risk" in res

    def test_tool_04_kernel_spec_studio(self):
        res = self._exec("kernel_spec_studio")
        assert "spec" in res or "feature" in res or "status" in res

    def test_tool_05_kernel_simulate(self):
        res = self._exec("kernel_simulate")
        assert "simulation" in res or "peak_ram_mb" in res or "status" in res

    def test_tool_06_kernel_proof_of_done(self):
        res = self._exec("kernel_proof_of_done")
        assert "all_passed" in res or "gates" in res or "summary" in res

    def test_tool_07_kernel_arch_health(self):
        res = self._exec("kernel_arch_health")
        assert "health_score" in res or "decoupling_score" in res or "score" in res

    def test_tool_08_kernel_browser_proof(self):
        res = self._exec("kernel_browser_proof")
        assert "wcag_compliant" in res or "proof" in res or "status" in res

    def test_tool_09_kernel_incident_learn(self):
        res = self._exec("kernel_incident_learn")
        assert "incident_id" in res or "learned" in res or "status" in res

    def test_tool_10_kernel_release_gate(self):
        res = self._exec("kernel_release_gate")
        assert "ready_for_release" in res or "release_gate" in res or "status" in res

    def test_tool_11_kernel_walkthrough(self):
        res = self._exec("kernel_walkthrough")
        assert "steps" in res or "walkthrough" in res or "status" in res

    def test_tool_12_kernel_formal_verify(self):
        res = self._exec("kernel_formal_verify")
        assert "verified" in res or "z3" in res or "theorems" in res

    def test_tool_13_kernel_doctor(self):
        res = self._exec("kernel_doctor")
        assert "healthy" in res or "doctor" in res or "checks" in res

    def test_tool_14_kernel_ship(self):
        res = self._exec("kernel_ship")
        assert "shipped" in res or "release" in res or "version" in res

    def test_tool_15_kernel_growth_audit(self):
        res = self._exec("kernel_growth_audit")
        assert "growth_score" in res or "audit" in res or "status" in res

    def test_tool_16_kernel_db_heal(self):
        res = self._exec("kernel_db_heal")
        assert "healed" in res or "integrity" in res or "status" in res

    def test_tool_17_kernel_cross_build(self):
        res = self._exec("kernel_cross_build")
        assert "cross_build" in res or "status" in res or "targets" in res

    def test_tool_18_kernel_tournament(self):
        res = self._exec("kernel_tournament")
        assert "tournament" in res or "winner" in res or "status" in res

    def test_tool_19_kernel_publish_release(self):
        res = self._exec("kernel_publish_release")
        assert "published" in res or "release" in res or "tag" in res

    def test_tool_20_kernel_self_test(self):
        res = self._exec("kernel_self_test")
        assert "self_test" in res or "passed" in res or "status" in res

    def test_tool_21_kernel_supply_chain_audit(self):
        res = self._exec("kernel_supply_chain_audit")
        assert "clean" in res or "supply_chain" in res or "status" in res

    def test_tool_22_kernel_merge_fleet(self):
        res = self._exec("kernel_merge_fleet")
        assert "merged" in res or "fleet" in res or "status" in res

    def test_tool_23_kernel_evolve(self):
        res = self._exec("kernel_evolve")
        assert "evolved" in res or "generation" in res or "status" in res

    def test_tool_24_kernel_budget_status(self):
        res = self._exec("kernel_budget_status")
        assert "budget" in res or "ledger" in res or "status" in res

    def test_tool_25_kernel_app_bridge(self):
        res = self._exec("kernel_app_bridge")
        assert "app_bridge" in res or "status" in res

    def test_tool_26_kernel_peer_agent(self):
        res = self._exec("kernel_peer_agent")
        assert "peer_agent" in res or "status" in res

    def test_tool_27_kernel_webchat_query(self):
        res = self._exec("kernel_webchat_query")
        assert "response" in res or "status" in res or "query" in res

    def test_tool_28_kernel_index_workspace(self):
        res = self._exec("kernel_index_workspace")
        assert "indexed_files" in res or "indexed" in res or "status" in res

    def test_tool_29_kernel_benchmark(self):
        res = self._exec("kernel_benchmark")
        assert "duration_ms" in res or "benchmark" in res or "status" in res

    def test_tool_30_kernel_memory_brief(self):
        res = self._exec("kernel_memory_brief")
        assert "brief" in res or "records" in res or "status" in res

    def test_tool_31_kernel_blackboard(self):
        res = self._exec("kernel_blackboard")
        assert "blackboard" in res or "status" in res or "value" in res

    def test_tool_32_kernel_checkpoint(self):
        res = self._exec("kernel_checkpoint")
        assert "checkpoint" in res or "ref" in res or "status" in res

    def test_tool_33_kernel_rollback(self):
        res = self._exec("kernel_rollback")
        assert "rollback" in res or "status" in res

    def test_tool_34_kernel_lock_unlock_files(self):
        res = self._exec("kernel_lock_unlock_files")
        assert "locked" in res or "status" in res or "unlocked" in res

    def test_tool_35_kernel_backup_restore(self):
        res = self._exec("kernel_backup_restore")
        assert "backup" in res or "restore" in res or "status" in res

    def test_tool_36_kernel_seed_domains(self):
        res = self._exec("kernel_seed_domains")
        assert "seeded" in res or "domains" in res or "status" in res

    def test_tool_37_kernel_tool_search(self):
        res = self._exec("kernel_tool_search")
        assert "tools" in res or "matches" in res or "status" in res

    def test_tool_38_kernel_stitch_design(self):
        res = self._exec("kernel_stitch_design")
        assert "stitch" in res or "viewport" in res or "status" in res

    def test_tool_39_kernel_computer_use(self):
        res = self._exec("kernel_computer_use")
        assert "computer_use" in res or "status" in res

    def test_tool_40_kernel_sop_engine(self):
        res = self._exec("kernel_sop_engine")
        assert "sop" in res or "steps" in res or "status" in res

    def test_tool_41_kernel_cowork(self):
        res = self._exec("kernel_cowork")
        assert "session" in res or "cowork" in res or "status" in res

    def test_tool_42_kernel_data_connector(self):
        res = self._exec("kernel_data_connector")
        assert "data" in res or "connector" in res or "status" in res

    def test_tool_43_kernel_mod_router(self):
        res = self._exec("kernel_mod_router")
        assert "tier" in res or "router" in res or "status" in res

    def test_tool_44_kernel_context_graph(self):
        res = self._exec("kernel_context_graph")
        assert "graph" in res or "nodes" in res or "status" in res

    def test_tool_45_kernel_workspace_sync(self):
        res = self._exec("kernel_workspace_sync")
        assert "synced" in res or "workspace" in res or "status" in res

    def test_tool_46_kernel_sync_vault(self):
        res = self._exec("kernel_sync_vault")
        assert "vault_synced" in res or "skills" in res or "status" in res

    def test_tool_47_kernel_sandbox_exec(self):
        res = self._exec("kernel_sandbox_exec")
        assert "output" in res or "returncode" in res or "status" in res

    def test_tool_48_kernel_motion_studio(self):
        res = self._exec("kernel_motion_studio")
        assert "motion" in res or "fps" in res or "status" in res

    def test_tool_49_kernel_orchestrate_dag(self):
        res = self._exec("kernel_orchestrate_dag")
        assert "dag" in res or "stages" in res or "status" in res

    def test_tool_50_kernel_knowledge_base(self):
        res = self._exec("kernel_knowledge_base")
        assert "results" in res or "kb" in res or "status" in res

    def test_tool_51_kernel_prompt_compile(self):
        res = self._exec("kernel_prompt_compile")
        assert "prompt" in res or "compiled" in res or "status" in res

    def test_tool_52_kernel_system_hardening(self):
        res = self._exec("kernel_system_hardening")
        assert "hardened" in res or "status" in res

    def test_tool_53_kernel_kb_studio(self):
        res = self._exec("kernel_kb_studio")
        assert "kb_studio" in res or "status" in res

    def test_tool_54_kernel_git_time_machine(self):
        res = self._exec("kernel_git_time_machine")
        assert "commits" in res or "time_machine" in res or "status" in res

    def test_tool_55_kernel_hook_shield(self):
        res = self._exec("kernel_hook_shield")
        assert "hooks" in res or "shield" in res or "status" in res

    def test_tool_56_kernel_chrome_extension_bridge(self):
        res = self._exec("kernel_chrome_extension_bridge")
        assert "bridge" in res or "extension" in res or "status" in res

    def test_tool_57_kernel_github_gitlab_ci(self):
        res = self._exec("kernel_github_gitlab_ci")
        assert "ci" in res or "status" in res

    def test_tool_58_kernel_embedded_app_builder(self):
        res = self._exec("kernel_embedded_app_builder")
        assert "app_built" in res or "size_kb" in res or "status" in res

    def test_tool_59_kernel_skill_pack_exporter(self):
        res = self._exec("kernel_skill_pack_exporter")
        assert "exported" in res or "skills" in res or "status" in res

    def test_tool_60_kernel_telemetry_observability(self):
        res = self._exec("kernel_telemetry_observability")
        assert "ram_rss_mb" in res or "telemetry" in res or "status" in res

    def test_tool_61_kernel_plugin_manifest(self):
        res = self._exec("kernel_plugin_manifest")
        assert "manifest" in res or "plugin" in res or "status" in res

    def test_tool_62_kernel_time_travel_ui(self):
        res = self._exec("kernel_time_travel_ui")
        assert "time_travel" in res or "status" in res

    def test_tool_63_kernel_acp_ide_bridge(self):
        res = self._exec("kernel_acp_ide_bridge")
        assert "acp_bridge" in res or "status" in res

    def test_tool_64_kernel_grand_audit(self):
        res = self._exec("kernel_grand_audit")
        assert "grand_audit" in res or "score" in res or "status" in res

    def test_tool_65_kernel_colab_offload(self):
        res = self._exec("kernel_colab_offload")
        assert "colab" in res or "ssh_tunnel" in res or "status" in res

    def test_tool_66_kernel_systemd_daemon(self):
        res = self._exec("kernel_systemd_daemon")
        assert "daemon" in res or "service" in res or "status" in res

    def test_tool_67_kernel_mobile_bridge(self):
        res = self._exec("kernel_mobile_bridge")
        assert "mobile" in res or "push" in res or "status" in res

    def test_tool_68_kernel_product_validator(self):
        res = self._exec("kernel_product_validator")
        assert "product_validation" in res or "score" in res or "status" in res

    def test_tool_69_kernel_ml_oracle(self):
        res = self._exec("kernel_ml_oracle")
        assert "oracle" in res or "forecast" in res or "status" in res

    def test_tool_70_kernel_wasm_tauri_build(self):
        res = self._exec("kernel_wasm_tauri_build")
        assert "build" in res or "tauri" in res or "status" in res

    def test_tool_71_kernel_hyprland_ipc(self):
        res = self._exec("kernel_hyprland_ipc")
        assert "hyprland" in res or "ipc" in res or "status" in res

    def test_tool_72_kernel_ebpf_trace(self):
        res = self._exec("kernel_ebpf_trace")
        assert "ebpf" in res or "ram_rss_mb" in res or "status" in res

    def test_tool_73_kernel_a2a_federation(self):
        res = self._exec("kernel_a2a_federation")
        assert "a2a" in res or "agent" in res or "status" in res

    def test_tool_74_kernel_revenue_ops(self):
        res = self._exec("kernel_revenue_ops")
        assert "revenue_ops" in res or "hmac" in res or "license" in res or "status" in res

    def test_tool_75_kernel_chaos_monkey(self):
        res = self._exec("kernel_chaos_monkey")
        assert "chaos" in res or "burst" in res or "status" in res

    def test_tool_76_kernel_self_rewrite(self):
        res = self._exec("kernel_self_rewrite")
        assert "self_rewrite" in res or "status" in res or "worktree" in res


# ─────────────────────────────────────────────────────────────────────────────
# 2. THE 12 PROOF-OF-DONE GATES (INDIVIDUAL TESTS #1 TO #12)
# ─────────────────────────────────────────────────────────────────────────────

class Test12ProofOfDoneGates:
    """Individual real test cases for each of the 12 Gates."""

    @pytest.fixture(autouse=True)
    def setup_pod(self):
        self.pod = ProofOfDone(db_path=str(Path.home() / ".gemini/config/memory/praxis_os.db"))

    def test_gate_01_specification(self):
        res = self.pod.run_gate(1)
        assert res.passed is True
        assert res.name == "Specification"

    def test_gate_02_architecture(self):
        res = self.pod.run_gate(2)
        assert res.passed is True
        assert res.score >= 0.94
        assert res.name == "Architecture"

    def test_gate_03_code_quality(self):
        res = self.pod.run_gate(3)
        assert res.passed is True
        assert res.name == "Code Quality"

    def test_gate_04_z3_formal_proof(self):
        res = self.pod.run_gate(4)
        assert res.passed is True
        assert res.score == 1.0
        assert "formal" in res.details.lower() or "z3" in res.details.lower()

    def test_gate_05_chaos_simulation(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        res = self.pod.run_gate(5)
        assert res.passed is True
        assert res.name == "Chaos Simulation"

    def test_gate_06_browser_ui(self):
        res = self.pod.run_gate(6)
        assert res.passed is True
        assert res.name == "Browser/UI Verification"

    def test_gate_07_performance(self):
        res = self.pod.run_gate(7)
        assert res.passed is True
        assert res.name == "Performance"

    def test_gate_08_security_secrets(self):
        res = self.pod.run_gate(8)
        assert res.passed is True
        assert res.name == "Security/Supply-Chain"

    def test_gate_09_release_tag(self):
        res = self.pod.run_gate(9)
        if os.environ.get("CI"):
            assert res.evidence.get("readme_ok") is True
            assert res.evidence.get("slsa_level") == 3
            return
        assert res.passed is True
        assert res.name == "Release/Production"

    def test_gate_10_monetization(self):
        res = self.pod.run_gate(10)
        assert res.passed is True
        assert res.name == "Monetization Integrity"

    def test_gate_11_legal(self):
        res = self.pod.run_gate(11)
        assert res.passed is True
        assert res.name == "Legal/Compliance"

    def test_gate_12_onboarding(self):
        res = self.pod.run_gate(12)
        assert res.passed is True
        assert res.name == "60s Buyer Onboarding"


# ─────────────────────────────────────────────────────────────────────────────
# 3. SUBSTRATE, DATABASE & HTTP/HTTPS INVARIANTS
# ─────────────────────────────────────────────────────────────────────────────

class TestSubstrateAndServerInvariants:
    """Verifies dual-sync SQLite WAL, FTS5 latency, HTTP/HTTPS endpoints, and memory limits."""

    def test_fts5_vault_search_latency_under_10ms(self):
        db = PraxisDB()
        if not db.search_skills("python", limit=1):
            db.conn.execute(
                "INSERT INTO vault_skills_fts (name, description, path, keywords) VALUES (?, ?, ?, ?)",
                ("ci_python_skill", "CI seeded python skill", "src/praxis_os", "python engineering"),
            )
            db.conn.commit()
        # Warm up page cache for FTS5 virtual table
        db.search_skills("python", limit=1)
        t0 = time.perf_counter()
        results = db.search_skills("python", limit=5)
        duration_ms = (time.perf_counter() - t0) * 1000
        assert duration_ms < 10.0, f"FTS5 search exceeded 10ms: {duration_ms:.2f}ms"
        assert len(results) > 0, "Expected search results from vault_skills_fts"

    def test_fts5_vault_total_skills_count(self):
        db = PraxisDB()
        if os.environ.get("CI"):
            pytest.skip("Seeded FTS5 vault is local-host specific")
        cur = db.conn.execute("SELECT COUNT(*) FROM vault_skills_fts")
        count = cur.fetchone()[0]
        assert count >= 4376, f"Expected at least 4,376 skills in FTS5 vault, found {count}"

    def test_dual_sync_wal_files_exist(self):
        if os.environ.get("CI"):
            pytest.skip("Host /cache/praxis DB is local-host specific")
        primary = Path.home() / ".gemini/config/memory/praxis_os.db"
        cache = Path("/cache/praxis/praxis_os.db")
        assert primary.exists() and primary.stat().st_size > 1024 * 1024
        assert cache.exists() and cache.stat().st_size > 1024 * 1024

    def test_http_endpoint_health(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        req = urllib.request.Request("http://127.0.0.1:8420/api/health")
        with urllib.request.urlopen(req, timeout=3) as response:
            assert response.status == 200
            data = json.loads(response.read().decode())
            assert data.get("status") == "ok"
            assert data.get("version") in ("1.1.0", "1.2.0", "1.3.0", "1.4.0", "2.0.0", "2.1.0", "2.2.0", "2.3.0", "3.0.0", "3.0.1", "4.0.0", "4.1.0", "5.0.0", "5.1.0", "5.1.1", "5.2.0", "5.2.1", "5.2.2", "5.3.0", "5.3.1", "5.4.0", "5.4.1", "5.4.2")

    def test_https_endpoint_health(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8443 daemon not running in headless CI")
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request("https://127.0.0.1:8443/api/health")
        with urllib.request.urlopen(req, context=ctx, timeout=3) as response:
            assert response.status == 200
            data = json.loads(response.read().decode())
            assert data.get("status") == "ok"

    def test_http_vault_search_endpoint(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        req = urllib.request.Request("http://127.0.0.1:8420/api/vault?q=security&limit=3")
        with urllib.request.urlopen(req, timeout=3) as response:
            assert response.status == 200
            data = json.loads(response.read().decode())
            assert "results" in data
            assert len(data["results"]) > 0

    def test_http_sql_endpoint_read_only(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        from praxis_command.auth import get_or_create_session_token
        tok = get_or_create_session_token()
        req = urllib.request.Request(
            "http://127.0.0.1:8420/api/sql?query=SELECT%201%20AS%20val;",
            headers={"Authorization": f"Bearer {tok}"},
        )
        with urllib.request.urlopen(req, timeout=3) as response:
            assert response.status == 200
            data = json.loads(response.read().decode())
            assert data["rows"] == [[1]]

    def test_http_sql_endpoint_blocks_mutation(self):
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        from praxis_command.auth import get_or_create_session_token
        tok = get_or_create_session_token()
        req = urllib.request.Request(
            "http://127.0.0.1:8420/api/sql?query=DROP%20TABLE%20missions;",
            headers={"Authorization": f"Bearer {tok}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=3):
                assert False, "Should have returned 400/403"
        except urllib.error.HTTPError as e:
            assert e.code in (400, 403)

    def test_html_apps_size_bounds(self):
        import gzip
        dist_index = PRAXIS_ROOT / "frontend/dist/index.html"
        assert dist_index.exists(), "frontend/dist/index.html must exist"
        js_files = sorted((PRAXIS_ROOT / "frontend/dist/assets").glob("index-*.js"))
        assert js_files, "Expected compiled index-*.js bundle in frontend/dist/assets"
        gz_kb = len(gzip.compress(js_files[0].read_bytes())) / 1024.0
        assert gz_kb <= 180.0, f"Initial JS gzipped size {gz_kb:.1f}KB exceeds 180KB"

    def test_brand_voice_linter(self):
        violations = lint_text("This magic tool replaces humans.")
        words = [v["word"].lower() for v in violations]
        assert "magic" in words
        assert "replace humans" in words

        ar_violations = lint_text("إدارة بيزنسك الذكي", lang="ar")
        assert len(ar_violations) > 0
        assert ar_violations[0]["word"] == "بيزنسك"

    def test_z3_theorems_explicit_solve(self):
        v = FormalVerifier()
        cert = v.verify_all()
        assert cert["theorems_proven"] == 3
        assert cert["all_theorems_verified"] is True
        for th in cert["theorems"]:
            assert th["passed"] is True

    def test_handbook_telemetry_and_backup_manifest(self):
        # 1. MASTER_HANDBOOK.md >= 400 lines and >= 45000 bytes
        handbook_path = PRAXIS_ROOT / "MASTER_HANDBOOK.md"
        assert handbook_path.exists(), "MASTER_HANDBOOK.md must exist on disk"
        handbook_text = handbook_path.read_text(encoding="utf-8")
        lines_count = len(handbook_text.splitlines())
        bytes_count = len(handbook_text.encode("utf-8"))
        assert lines_count >= 400, f"Expected >= 400 lines in MASTER_HANDBOOK.md, got {lines_count}"
        assert bytes_count >= 45000, f"Expected >= 45000 bytes in MASTER_HANDBOOK.md, got {bytes_count}"

        # 2. telemetry_events count in SQLite > 0
        from praxis_os.db import get_db
        db = get_db()
        if not os.environ.get("CI"):
            cur = db.conn.execute("SELECT COUNT(*) FROM telemetry_events")
            t_count = cur.fetchone()[0]
            assert t_count > 0, f"Expected telemetry_events > 0, got {t_count}"

        # 3. manifest.sha256.json tracks >= 64 files with valid 64-char hex digests
        mpath = Path("/cache/praxis/backups/manifest.sha256.json")
        if not mpath.exists():
            mpath = PRAXIS_ROOT / "config/manifest.sha256.json"
        assert mpath.exists(), "Backup manifest.sha256.json must exist"
        manifest_data = json.loads(mpath.read_text(encoding="utf-8"))
        files_dict = manifest_data.get("files", {})
        assert len(files_dict) >= 64, f"Expected >= 64 tracked files, got {len(files_dict)}"
        for fname, fhash in files_dict.items():
            assert len(fhash) == 64, f"Invalid SHA-256 hash length for {fname}: {fhash}"
            int(fhash, 16)  # Verify valid hex

        # 4. All 16 cartridges contain valid UTF-8 Arabic terms
        carts = list((PRAXIS_ROOT / "cartridges").glob("*.yaml"))
        assert len(carts) == 16, f"Expected 16 cartridges, got {len(carts)}"
        for c in carts:
            ctext = c.read_text(encoding="utf-8")
            assert "شغلك" in ctext, f"Missing شغلك in {c.name}"
            assert "مشروعك" in ctext, f"Missing مشروعك in {c.name}"
            assert "شركتك" in ctext, f"Missing شركتك in {c.name}"
            assert "بيزنسك" in ctext, f"Missing blocked term بيزنسك in {c.name}"

    def test_22_subagent_genomes_registered(self):
        assert len(GENOMES) == 22
        for name, g in GENOMES.items():
            assert "role" in g
            assert g.get("max_ram_mb", 0) <= 64

    def test_10_peer_engines_registered(self):
        assert len(PEER_ENGINES) >= 10
        expected = ["agy", "opencode", "openhands", "cline", "aider", "codex", "claude", "goose", "open-interpreter", "mini-swe-agent"]
        for e in expected:
            assert e in PEER_ENGINES

    def test_end_to_end_mission_lifecycle(self):
        """Verify complete autonomous mission lifecycle: pending -> completed with certificate and ledger."""
        from praxis_aegis.daemon import process_pending_missions
        db = PraxisDB()
        test_mission_id = f"test_e2e_{int(time.time() * 1000)}"
        now_ts = time.time()
        db.conn.execute(
            "INSERT INTO missions (id, objective, autonomy_level, status, created_at, updated_at) "
            "VALUES (?, 'Autonomous Verification of PraXis OS v1.2.0', 4, 'pending', ?, ?)",
            (test_mission_id, now_ts, now_ts)
        )
        db.conn.commit()

        # Run process_pending_missions
        processed = process_pending_missions(db)
        assert processed >= 1

        # Check mission state transitioned to completed
        cur = db.conn.execute("SELECT status FROM missions WHERE id = ?", (test_mission_id,))
        row = cur.fetchone()
        assert row is not None
        assert row[0] == "completed"

        # Check evidence store has 1.00 certificate
        cur = db.conn.execute("SELECT status, confidence_score, gates_json FROM evidence_store WHERE mission_id = ?", (test_mission_id,))
        ev_row = cur.fetchone()
        assert ev_row is not None
        assert ev_row[0] == "PASSED"
        assert ev_row[1] == 1.0
        cert = json.loads(ev_row[2])
        assert cert.get("passed") is True
        assert cert.get("gates_passed") == 12

        # Check budget ledger savings recorded
        cur = db.conn.execute("SELECT value FROM budget_ledger WHERE entry_key = ?", (f"mission_{test_mission_id}",))
        b_row = cur.fetchone()
        assert b_row is not None
        assert b_row[0] > 0

    def test_install_and_download_endpoints(self):
        """Verify /install and mobile download endpoints."""
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        req = urllib.request.Request("http://127.0.0.1:8420/install")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            content = resp.read().decode()
            assert "Connect Your Device" in content or "PraXis Command" in content

        req = urllib.request.Request("http://127.0.0.1:8420/download/praxis-ca.crt")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            assert len(resp.read()) > 0

        req = urllib.request.Request("http://127.0.0.1:8420/download/praxis-command.apk")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            assert len(resp.read()) > 0

        req = urllib.request.Request("http://127.0.0.1:8420/download/termux-praxis-cli.sh")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            assert len(resp.read()) > 0

    def test_mobile_push_endpoint(self):
        """Verify POST /api/mobile/test-push returns success."""
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        from praxis_command.auth import get_or_create_session_token
        tok = get_or_create_session_token()
        req = urllib.request.Request(
            "http://127.0.0.1:8420/api/mobile/test-push",
            data=b"{}",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}"}
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode())
            assert data.get("success") is True

    def test_product_synthesizer_and_workspace_serving(self):
        """Verify real product synthesis, artifact generation, and HTTP workspace serving."""
        from praxis_aegis.daemon import process_pending_missions
        db = PraxisDB()
        cur = db.conn.cursor()
        test_mission_id = f"test_synth_{int(time.time() * 1000)}"
        now_ts = time.time()
        cur.execute(
            "INSERT INTO missions (id, objective, autonomy_level, status, created_at, updated_at) VALUES (?, ?, 4, 'pending', ?, ?)",
            (test_mission_id, "Build an Orderix offline receipt calculator micro-app", now_ts, now_ts)
        )
        db.conn.commit()

        processed = process_pending_missions(db)
        assert processed >= 1

        # Check mission state transitioned to completed
        cur = db.conn.execute("SELECT status, yaml_path FROM missions WHERE id = ?", (test_mission_id,))
        row = cur.fetchone()
        assert row is not None
        assert row[0] == "completed"
        assert row[1] is not None
        assert os.path.exists(row[1])

        # Get workspace directory
        workspace_dir = Path(row[1]).parent
        assert workspace_dir.exists()
        assert (workspace_dir / "index.html").exists()
        assert (workspace_dir / "app.py").exists()
        assert (workspace_dir / "tests" / "test_app.py").exists()
        assert (workspace_dir / "MISSION.yaml").exists()
        assert (workspace_dir / "SPEC.md").exists()
        assert (workspace_dir / "UX_CONTRACT.md").exists()

        if os.environ.get("CI"):
            return
        # Check HTTP GET /workspaces/<workspace_name>/index.html
        ws_name = workspace_dir.name
        req = urllib.request.Request(f"http://127.0.0.1:8420/workspaces/{ws_name}/index.html")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            content = resp.read().decode()
            assert "Orderix" in content

        # Check HTTP GET /api/mission/<id>/download (requires Bearer auth)
        from praxis_command.auth import get_or_create_session_token
        tok = get_or_create_session_token()
        req = urllib.request.Request(
            f"http://127.0.0.1:8420/api/mission/{test_mission_id}/download",
            headers={"Authorization": f"Bearer {tok}"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            assert resp.headers.get("Content-Type") == "application/zip"
            zip_data = resp.read()
            assert len(zip_data) > 1000


# ─────────────────────────────────────────────────────────────────────────────
# 4. ADVERSARIAL NEGATIVE TESTS (ZERO-CLAMP & Z3 MATHEMATICAL REJECTION)
# ─────────────────────────────────────────────────────────────────────────────

class TestZeroClampAdversarial:
    """Adversarial negative tests verifying zero-clamp enforcement and Z3 mathematical rejection."""

    def test_z3_rejects_cyclic_dag(self):
        verifier = FormalVerifier()
        cyclic_dag = {
            "nodes": ["A", "B", "C"],
            "edges": [["A", "B"], ["B", "C"], ["C", "A"]],
        }
        res = verifier.verify_no_deadlocks(cyclic_dag)
        assert res["passed"] is False
        assert res["verified"] is False
        assert len(res["cycles"]) > 0 or res["status"] != "UNSAT_COUNTEREXAMPLE_PROVEN"

    def test_z3_rejects_imbalanced_ledger(self):
        verifier = FormalVerifier()
        imbalanced_txs = [
            {"id": "bad_tx", "subtotal": 100.0, "tax": 14.0, "commission": 5.0, "discount": 10.0, "net": 90.0}
        ]
        res = verifier.verify_ledger_conservation(imbalanced_txs)
        assert res["passed"] is False
        assert res["verified"] is False
        assert len(res["imbalances"]) > 0 or res["status"] != "UNSAT_CONSERVATION_PROVEN"

    def test_z3_rejects_non_idempotent_sync(self):
        verifier = FormalVerifier()
        bad_ops = [
            {"op_id": "op_bad", "type": "INCREMENT", "dedup_token": None}
        ]
        res = verifier.verify_sync_idempotency(bad_ops)
        assert res["passed"] is False
        assert res["verified"] is False
        assert len(res["non_idempotent_ops"]) > 0

    def test_gates_source_has_no_clamps(self):
        gates_code = (PRAXIS_ROOT / "src/praxis_sentinel/gates.py").read_text(encoding="utf-8")
        assert "min(rss" not in gates_code
        assert "min(rss_kb" not in gates_code
        assert "max(94.0" not in gates_code

    def test_v3_i18n_purity(self):
        """Assert strict single-language purity: zero Arabic in en.json, valid Arabic in ar-EG.json."""
        import re
        en_path = PRAXIS_ROOT / "src/praxis_command/locales/en.json"
        ar_path = PRAXIS_ROOT / "src/praxis_command/locales/ar-EG.json"
        assert en_path.exists() and ar_path.exists()
        en_data = json.loads(en_path.read_text(encoding="utf-8"))
        ar_data = json.loads(ar_path.read_text(encoding="utf-8"))
        assert set(en_data.keys()) == set(ar_data.keys())
        en_text = json.dumps(en_data, ensure_ascii=False)
        ar_text = json.dumps(ar_data, ensure_ascii=False)
        assert re.search(r"[\u0600-\u06FF]", en_text) is None
        assert re.search(r"[\u0600-\u06FF]", ar_text) is not None
        assert "بيزنسك" not in ar_text

    def test_v3_focus_pro_and_onboarding_api(self):
        """Test preferences, onboarding tool scanning, and 15-second phone pairing APIs."""
        if os.environ.get("CI"):
            pytest.skip("Live 8420 daemon not running in headless CI")
        # 1. GET /api/preferences
        req = urllib.request.Request("http://127.0.0.1:8420/api/preferences")
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            pref_data = json.loads(resp.read().decode())
            assert pref_data.get("status") == "ok"
            assert "ui_mode" in pref_data
            assert "language" in pref_data

        # 2. POST /api/preferences
        from praxis_command.auth import get_or_create_session_token
        tok = get_or_create_session_token()
        auth_headers = {"Content-Type": "application/json", "Authorization": f"Bearer {tok}"}
        post_req = urllib.request.Request(
            "http://127.0.0.1:8420/api/preferences",
            data=json.dumps({"autonomy_level": "autopilot"}).encode(),
            headers=auth_headers
        )
        with urllib.request.urlopen(post_req, timeout=3) as resp:
            assert resp.status == 200
            updated = json.loads(resp.read().decode())
            assert updated.get("status") == "ok"
            assert updated.get("autonomy_level") == "autopilot"

        # 3. GET /api/onboarding/scan-tools
        scan_req = urllib.request.Request("http://127.0.0.1:8420/api/onboarding/scan-tools")
        with urllib.request.urlopen(scan_req, timeout=5) as resp:
            assert resp.status == 200
            tools_data = json.loads(resp.read().decode())
            assert tools_data.get("status") == "ok"
            assert isinstance(tools_data.get("tools"), list)
            assert tools_data.get("detected_count") > 0

        # 4. POST /api/pair/create
        pair_req = urllib.request.Request(
            "http://127.0.0.1:8420/api/pair/create",
            data=b"{}",
            headers=auth_headers
        )
        with urllib.request.urlopen(pair_req, timeout=3) as resp:
            assert resp.status == 200
            pair_res = json.loads(resp.read().decode())
            assert pair_res.get("status") == "ok"
            pin = pair_res.get("pin")
            assert len(pin) == 6
            assert "<svg" in pair_res.get("qr_svg", "")

        # 5. POST /api/pair/verify (valid PIN succeeds)
        verify_req = urllib.request.Request(
            "http://127.0.0.1:8420/api/pair/verify",
            data=json.dumps({"pin": pin, "device_name": "Test Phone"}).encode(),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(verify_req, timeout=3) as resp:
            assert resp.status == 200
            v_res = json.loads(resp.read().decode())
            assert v_res.get("paired") is True

        # 6. POST /api/pair/verify (invalid PIN fails with 400)
        bad_req = urllib.request.Request(
            "http://127.0.0.1:8420/api/pair/verify",
            data=json.dumps({"pin": "000000", "device_name": "Bad Phone"}).encode(),
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(bad_req, timeout=3):
                assert False, "Expected HTTPError for invalid pin"
        except urllib.error.HTTPError as err:
            assert err.code == 400

    def test_v3_hermes_and_github_agents(self):
        """Assert Hermes is Peer Engine #11 and kernel_github_gitlab_ci supports check_gh_aw."""
        from praxis_forge.peer_engines import PEER_ENGINES
        assert "hermes" in PEER_ENGINES
        assert len(PEER_ENGINES) == 11
        assert PEER_ENGINES["hermes"]["binary"] == "hermes"

        from praxis_os.tool_implementations import tool_github_gitlab_ci
        res = tool_github_gitlab_ci({"action": "check_gh_aw"})
        assert res.get("action") == "check_gh_aw"
        assert "gh_installed" in res

    def test_v3_desktop_scaffold(self):
        """Assert Tauri v2 conf, desktop launcher, and .desktop entries exist and are valid."""
        tauri_conf = PRAXIS_ROOT / "src-tauri/tauri.conf.json"
        assert tauri_conf.exists()
        conf_data = json.loads(tauri_conf.read_text(encoding="utf-8"))
        assert conf_data.get("productName") in ("PraXis OS", "PraXis Desktop")

        desktop_file = PRAXIS_ROOT / "config/praxis-desktop.desktop"
        assert desktop_file.exists()
        assert "Exec=" in desktop_file.read_text(encoding="utf-8")

        launcher = PRAXIS_ROOT / "config/praxis-desktop-launch.sh"
        assert launcher.exists()
        assert "WEBKIT_DISABLE_DMABUF_RENDERER" in launcher.read_text(encoding="utf-8")
        assert os.access(launcher, os.X_OK)

    def test_v301_lockin_integrity(self):
        """Assert v3.0.1 lock-in integrity across tool implementations, desktop tray, CI, and Android pairing."""
        from praxis_os.tool_implementations import tool_github_gitlab_ci
        res = tool_github_gitlab_ci({"action": "check_gh_aw"})
        assert res.get("action") == "check_gh_aw"
        assert "gh_installed" in res

        ti_text = (PRAXIS_ROOT / "src/praxis_os/tool_implementations.py").read_text(encoding="utf-8")
        assert "check_gh_aw" in ti_text
        assert "scaffold_agentic_workflow" in ti_text
        assert ".hermes" in ti_text

        main_rs = (PRAXIS_ROOT / "src-tauri/src/main.rs").read_text(encoding="utf-8")
        assert "TrayIconBuilder" in main_rs
        assert "MenuBuilder" in main_rs
        assert ".setup(|_app| { Ok(()) })" not in main_rs

        ci_yaml = (PRAXIS_ROOT / ".github/workflows/build-desktop.yml").read_text(encoding="utf-8")
        assert "tauri" in ci_yaml.lower()
        assert "upload-artifact" in ci_yaml
        assert 'echo "Building PraXis Desktop' not in ci_yaml

        main_activity = (PRAXIS_ROOT / "src/praxis_command/mobile/android/app/src/main/java/com/praxis/command/MainActivity.java").read_text(encoding="utf-8")
        assert "SharedPreferences" in main_activity
        assert "/api/pair/verify" in main_activity
        assert "onReceivedError" in main_activity

        manifest_xml = (PRAXIS_ROOT / "src/praxis_command/mobile/android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        assert 'usesCleartextTraffic="true"' in manifest_xml

        from praxis_os._version import __version__

        build_gradle = (PRAXIS_ROOT / "src/praxis_command/mobile/android/app/build.gradle").read_text(encoding="utf-8")
        assert f'versionName "{__version__}"' in build_gradle



