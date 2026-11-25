"""PraXis OS v5.2.0 Multi-Company, Sister-Company, Brand & Team Portfolio tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from praxis_forge.factory_runner import FactoryRunner
from praxis_os.db import PraxisDB
from praxis_os.kernel_facade import handle_v5_get, handle_v5_write
from praxis_os.portfolio_engine import (
    create_org_relationship,
    get_brand_tokens,
    get_portfolio_tree,
    sanitize_inline_svg,
    upsert_brand,
    upsert_org,
)
from praxis_sentinel.brand_linter import lint_text


def test_holding_mother_subsidiary_sister_and_tree(tmp_path: Path) -> None:
    db = PraxisDB(tmp_path / "praxis_v52.db")
    try:
        holding = upsert_org(db, {"name": "Nile Holding Group", "org_type": "holding"})
        mother = upsert_org(
            db,
            {"name": "Nile Cloud Mother", "org_type": "mother", "parent_org_id": holding["id"]},
        )
        sub_a = upsert_org(
            db,
            {"name": "Nile Pay Subsidiary", "org_type": "subsidiary", "parent_org_id": mother["id"]},
        )
        sub_b = upsert_org(
            db,
            {"name": "Nile Health Sister", "org_type": "sister", "parent_org_id": mother["id"]},
        )
        rel = create_org_relationship(db, sub_a["id"], sub_b["id"], relation_type="sister_of")
        assert rel["relation_type"] == "sister_of"

        tree = get_portfolio_tree(db)
        assert tree["totals"]["organizations"] == 4
        assert tree["totals"]["relationships"] == 1
        assert len(tree["tree"]) == 1
        assert tree["tree"][0]["id"] == holding["id"]
        assert tree["tree"][0]["children"][0]["id"] == mother["id"]
        assert len(tree["tree"][0]["children"][0]["children"]) == 2
    finally:
        db.close()


def test_brand_svg_sanitization_and_linter(tmp_path: Path) -> None:
    dirty_svg = (
        '<svg viewBox="0 0 32 32" onload="alert(1)"><script>evil()</script>'
        '<img src="https://evil.com/x.png"/><circle cx="16" cy="16" r="8"/></svg>'
    )
    clean = sanitize_inline_svg(dirty_svg)
    assert "<script" not in clean.lower()
    assert "<img" not in clean.lower()
    assert "onload" not in clean.lower()
    assert "<circle" in clean

    db = PraxisDB(tmp_path / "praxis_brand.db")
    try:
        org = upsert_org(db, {"name": "Alpha Studio", "org_type": "studio"})
        brand = upsert_brand(
            db,
            {
                "org_id": org["id"],
                "name": "Alpha Brand",
                "tagline": "Built clean",
                "primary_color": "#00F0FF",
                "accent_color": "#8B5CF6",
                "logo_svg": dirty_svg,
                "voice_tone": {"banned_terms": ["legacy_slop"]},
            },
        )
        assert "<script" not in brand["logo_svg"].lower()
        tokens = get_brand_tokens(db, brand["id"])
        assert tokens is not None
        assert tokens["primary_color"] == "#00F0FF"

        violations = lint_text("Using legacy_slop here", lang="en", extra_banned_terms=["legacy_slop"])
        assert any(v.get("word") == "legacy_slop" for v in violations)
    finally:
        db.close()


def test_brand_injection_into_factory_runner_and_prompt(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setenv("PRAXIS_FACTORY_DIR", str(tmp_path / "workspaces"))
    db = PraxisDB(tmp_path / "praxis_factory_brand.db")
    captured_prompts: list[str] = []

    def fake_infer(prompt: str, sys_prompt: str) -> dict[str, Any]:
        captured_prompts.append(prompt)
        return {
            "provider": "fake-cloud",
            "text": '{"files": [{"path": "main.py", "content": "def ok(): return True\\n"}, '
            '{"path": "test_main.py", "content": "from main import ok\\ndef test_ok(): assert ok()\\n"}]}',
        }

    try:
        org = upsert_org(db, {"name": "Cairo Robotics", "org_type": "mother", "github_org": "cairo-robotics"})
        brand = upsert_brand(
            db,
            {
                "org_id": org["id"],
                "name": "CairoBot",
                "tagline": "Fast Local Robotics",
                "primary_color": "#10B981",
                "accent_color": "#F59E0B",
                "voice_tone": {"banned_terms": ["bloatware"]},
            },
        )
        tokens = get_brand_tokens(db, brand["id"])
        runner = FactoryRunner(db=db, ai_infer_fn=fake_infer, prefer_cli=False)
        plan_res = runner.create_and_plan_run(
            "Build a fast telemetry service",
            title="Telemetry Console",
            org_id=org["id"],
            brand_id=brand["id"],
            shared_scope="company",
            brand_context=tokens,
        )
        run = plan_res["run"]
        assert run["org_id"] == org["id"]
        assert run["brand_id"] == brand["id"]
        spec_text = (Path(run["workspace_path"]) / "PRODUCT_SPEC.json").read_text(encoding="utf-8")
        assert "CairoBot" in spec_text

        res = runner.approve_and_run(run["id"])
        assert res["ok"] is True
        assert captured_prompts
        assert "CairoBot" in captured_prompts[0]
        assert "#10B981" in captured_prompts[0]
        assert "bloatware" in captured_prompts[0]
    finally:
        db.close()


def test_cross_company_shared_scope_and_team_governance(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setenv("PRAXIS_FACTORY_DIR", str(tmp_path / "workspaces"))
    monkeypatch.setattr("praxis_forge.factory_runner._detect_peer_coding_cli", lambda: None)
    monkeypatch.setattr(
        "praxis_mind.router.execute_inference",
        lambda prompt, sys_prompt="": {
            "provider": "mock",
            "text": '{"files": [{"path": "main.py", "content": "def ok(): return True\\n"}, '
            '{"path": "test_main.py", "content": "from main import ok\\ndef test_ok(): assert ok()\\n"}]}',
        },
    )
    db = PraxisDB(tmp_path / "praxis_team.db")
    try:
        res_a = handle_v5_write("POST", "/api/v4/orgs", {"name": "Org Alpha", "org_type": "mother"}, db=db)
        assert res_a is not None
        code, org_a_resp = res_a
        assert code in (200, 201)
        org_a = org_a_resp["organization"]["id"]

        res_b = handle_v5_write("POST", "/api/v4/orgs", {"name": "Org Beta", "org_type": "sister"}, db=db)
        assert res_b is not None
        code, org_b_resp = res_b
        assert code in (200, 201)
        org_b = org_b_resp["organization"]["id"]

        db.upsert_factory_run({
            "id": "run_priv_a",
            "title": "Private A",
            "intent": "Intent",
            "workspace_path": "/tmp/a",
            "branch_name": "main",
            "org_id": org_a,
            "shared_scope": "private",
        })
        db.upsert_factory_run({
            "id": "run_shared_grp",
            "title": "Shared Group",
            "intent": "Intent",
            "workspace_path": "/tmp/g",
            "branch_name": "main",
            "org_id": org_a,
            "shared_scope": "holding_group",
        })

        get_b = handle_v5_get("/api/v4/factory/runs", {"org_id": [org_b]}, db=db)
        assert get_b is not None
        code, runs_b = get_b
        assert code == 200
        ids_b = {r["id"] for r in runs_b["runs"]}
        assert "run_shared_grp" in ids_b
        assert "run_priv_a" not in ids_b

        # Team Mode + require_lead_approval check
        handle_v5_write("POST", "/api/v4/team/config", {"mode": "team", "approval_policy": "require_lead_approval"}, db=db)
        eng_res = handle_v5_write("POST", "/api/v4/team/members", {"display_name": "Dev", "role": "engineer"}, db=db)
        assert eng_res is not None
        _, eng_resp = eng_res
        eng_id = eng_resp["member"]["id"]

        run_res = handle_v5_write("POST", "/api/v4/factory/runs", {"title": "Team App", "intent": "Build CLI", "org_id": org_a}, db=db)
        assert run_res is not None
        _, run_resp = run_res
        run_id = run_resp["run"]["id"]

        block_res = handle_v5_write("POST", f"/api/v4/factory/runs/{run_id}/approve", {"actor_id": eng_id}, db=db)
        assert block_res is not None
        status_block, block_resp = block_res
        assert status_block == 403
        assert block_resp["ok"] is False

        ok_res = handle_v5_write("POST", f"/api/v4/factory/runs/{run_id}/approve", {"actor_id": "owner_local"}, db=db)
        assert ok_res is not None
        status_ok, ok_resp = ok_res
        assert status_ok == 200
        assert ok_resp["ok"] is True

        audit_res = handle_v5_get("/api/v4/team/audit", {}, db=db)
        assert audit_res is not None
        _, audit = audit_res
        assert any(a["action"] == "factory.approve" for a in audit["audit_log"])
    finally:
        db.close()


def test_team_mode_approval_security_hardening(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setenv("PRAXIS_FACTORY_DIR", str(tmp_path / "workspaces"))
    monkeypatch.setattr("praxis_forge.factory_runner._detect_peer_coding_cli", lambda: None)
    monkeypatch.setattr(
        "praxis_mind.router.execute_inference",
        lambda prompt, sys_prompt="": {
            "provider": "mock",
            "text": '{"files": [{"path": "main.py", "content": "def ok(): return True\\n"}, '
            '{"path": "test_main.py", "content": "from main import ok\\ndef test_ok(): assert ok()\\n"}]}',
        },
    )
    db = PraxisDB(tmp_path / "praxis_team_sec.db")
    try:
        handle_v5_write("POST", "/api/v4/team/config", {"mode": "team", "approval_policy": "require_lead_approval"}, db=db)
        eng_res = handle_v5_write("POST", "/api/v4/team/members", {"display_name": "Dev", "role": "engineer"}, db=db)
        assert eng_res is not None
        eng_id = eng_res[1]["member"]["id"]

        lead_res = handle_v5_write("POST", "/api/v4/team/members", {"display_name": "Lead", "role": "lead"}, db=db)
        assert lead_res is not None
        lead_id = lead_res[1]["member"]["id"]

        run_res = handle_v5_write("POST", "/api/v4/factory/runs", {"title": "Hardened App", "intent": "Build CLI"}, db=db)
        assert run_res is not None
        run_id = run_res[1]["run"]["id"]

        # (a) Omitting actor_id -> 403
        res_no_actor = handle_v5_write("POST", f"/api/v4/factory/runs/{run_id}/approve", {}, db=db)
        assert res_no_actor is not None and res_no_actor[0] == 403

        # (b) Non-lead actor_id -> 403
        res_eng = handle_v5_write("POST", f"/api/v4/factory/runs/{run_id}/approve", {"actor_id": eng_id}, db=db)
        assert res_eng is not None and res_eng[0] == 403

        # (c) Spoofing approved_by_lead=True as non-lead -> 403
        res_spoof = handle_v5_write(
            "POST",
            f"/api/v4/factory/runs/{run_id}/approve",
            {"actor_id": eng_id, "approved_by_lead": True},
            db=db,
        )
        assert res_spoof is not None and res_spoof[0] == 403

        # (d) Active lead -> 200
        res_lead = handle_v5_write("POST", f"/api/v4/factory/runs/{run_id}/approve", {"actor_id": lead_id}, db=db)
        assert res_lead is not None and res_lead[0] == 200
        assert res_lead[1]["ok"] is True
    finally:
        db.close()
