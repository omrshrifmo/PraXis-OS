#!/usr/bin/env python3
"""PraXis OS — CLI entry point"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from praxis_os._version import __version__ as VERSION

console = Console()
PRAXIS_ROOT = Path(__file__).parent.parent.parent


@click.group()
@click.version_option(VERSION, prog_name="praxis-os")
def main() -> None:
    """PraXis OS — The Autonomous Software Civilization CLI."""


@main.command("doctor")
@click.option("--fix", is_flag=True, default=False, help="Auto-fix detected issues")
def doctor(fix: bool) -> None:
    """Run health checks across all PraXis OS subsystems."""
    t0 = time.monotonic()
    console.print(Panel(f"[cyan]PraXis OS Doctor[/] v{VERSION}", border_style="cyan"))

    checks: dict[str, dict] = {}

    # 1. Database
    try:
        sys.path.insert(0, str(PRAXIS_ROOT / "src"))
        from praxis_os.db import PraxisDB
        db = PraxisDB()
        db.migrate_from_legacy()
        tables = db.list_tables()
        checks["database"] = {"ok": len(tables) >= 16, "details": f"{len(tables)}/16 tables"}
    except Exception as e:
        checks["database"] = {"ok": False, "details": str(e)}

    # 2. MCP tools
    try:
        from praxis_os.mcp_server import TOOLS
        checks["mcp_tools"] = {"ok": len(TOOLS) >= 76, "details": f"{len(TOOLS)}/76 tools"}
    except Exception as e:
        checks["mcp_tools"] = {"ok": False, "details": str(e)}

    # 3. Directory structure
    required = ["src/praxis_os", "src/praxis_mind", "src/praxis_forge",
                "src/praxis_sentinel", "src/praxis_command/web_suite"]
    missing = [d for d in required if not (PRAXIS_ROOT / d).exists()]
    checks["directories"] = {"ok": not missing, "details": f"{len(required)-len(missing)}/{len(required)} present"}

    # 4. HTML apps
    web_dir = PRAXIS_ROOT / "src/praxis_command/web_suite"
    apps = ["command_cockpit.html", "genesis_portal.html", "time_travel.html",
            "interactive_app.html", "kb_prompt_studio.html", "motion_studio.html",
            "stitch_preview.html", "data_sheet.html", "whiteboard.html"]
    present = sum(1 for a in apps if (web_dir / a).exists())
    checks["html_apps"] = {"ok": present == 9, "details": f"{present}/9 apps"}

    # 5. Git repo
    result = subprocess.run(["git", "log", "--oneline", "-1"], cwd=str(PRAXIS_ROOT),
                            capture_output=True, text=True)
    checks["git"] = {"ok": result.returncode == 0 and bool(result.stdout.strip()),
                     "details": result.stdout.strip() or "no commits"}

    # 6. systemd services
    svc_result = subprocess.run(
        ["systemctl", "--user", "is-active", "praxis-command"],
        capture_output=True, text=True,
    )
    checks["praxis_command_service"] = {
        "ok": svc_result.stdout.strip() == "active",
        "details": svc_result.stdout.strip(),
    }

    # 7. Command server
    import urllib.request
    try:
        with urllib.request.urlopen("http://127.0.0.1:8420/api/health", timeout=2) as r:
            checks["command_server"] = {"ok": r.status == 200, "details": f"HTTP {r.status} on :8420"}
    except Exception as e:
        checks["command_server"] = {"ok": False, "details": f"Not running: {e}"}

    # Render results table
    table = Table(title="PraXis OS Health Report", border_style="dim")
    table.add_column("Check", style="white")
    table.add_column("Status", justify="center")
    table.add_column("Details", style="dim")

    all_ok = True
    for check_name, info in checks.items():
        ok = info.get("ok", False)
        if not ok:
            all_ok = False
        status = "[green]✓ OK[/]" if ok else "[red]✗ FAIL[/]"
        table.add_row(check_name.replace("_", " ").title(), status, info.get("details", ""))

    console.print(table)

    duration_ms = (time.monotonic() - t0) * 1000
    emoji = "✅" if all_ok else "⚠️"
    console.print(f"\n{emoji} Health: {'ALL SYSTEMS NOMINAL' if all_ok else 'ISSUES DETECTED'} [{duration_ms:.1f}ms]")
    sys.exit(0 if all_ok else 1)


@main.command("self-test")
@click.option("--verbose", "-v", is_flag=True)
def self_test(verbose: bool) -> None:
    """Run the 76-MCP + 12-Gate master self-test suite."""
    console.print(Panel("[cyan]PraXis OS Self-Test Suite[/]", border_style="cyan"))
    import shutil
    pytest_bin = shutil.which("pytest") or "pytest"
    result = subprocess.run(
        [pytest_bin, "tests/", ("-v" if verbose else "-q"),
         "--tb=short", "--no-header"],
        cwd=str(PRAXIS_ROOT),
    )
    sys.exit(result.returncode)


@main.command("status")
def status() -> None:
    """Show live PraXis OS status."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_os.mcp_server import TOOLS

    console.print(Panel(
        f"[bold cyan]PraXis OS[/] v{VERSION}\n"
        f"[dim]Intelligence, made real.[/]\n"
        f"Root: {PRAXIS_ROOT}\n"
        f"MCP Tools: [green]{len(TOOLS)}[/]/76\n"
        f"Port: [cyan]8420[/]",
        border_style="cyan",
        title="Status",
    ))


@main.command("db")
@click.argument("action", type=click.Choice(["migrate", "tables", "stats"]))
def db_cmd(action: str) -> None:
    """Database management commands."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_os.db import PraxisDB
    db = PraxisDB()

    if action == "migrate":
        result = db.migrate_from_legacy()
        console.print_json(json.dumps(result, indent=2))
    elif action == "tables":
        tables = db.list_tables()
        for t in tables:
            console.print(f"  [cyan]•[/] {t}")
        console.print(f"\n[green]{len(tables)}/16 tables present[/]")
    elif action == "stats":
        tables = db.list_tables()
        for t in tables:
            try:
                count = db.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]  # noqa: S608
                console.print(f"  [cyan]{t}[/]: {count} rows")
            except Exception:
                pass


@main.command("gates")
def gates_cmd() -> None:
    """Run all 12 Proof-of-Done gates and display immutable scorecard."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_sentinel.gates import ProofOfDone
    pod = ProofOfDone()
    results = pod.run_all_gates(str(PRAXIS_ROOT))

    table = Table(title="PraXis Sentinel — 12-Gate Proof-of-Done Scorecard")
    table.add_column("Gate", justify="center", style="cyan")
    table.add_column("Name", style="bold")
    table.add_column("Score", justify="right")
    table.add_column("Status", justify="center")
    table.add_column("Details", style="dim")

    all_passed = True
    for r in results:
        status_str = "[green]✓ PASS[/]" if r.passed else "[red]✗ FAIL[/]"
        if not r.passed:
            all_passed = False
        table.add_row(str(r.gate_id), r.name, f"{r.score:.2f}", status_str, r.details[:50])

    console.print(table)
    if all_passed:
        console.print("\n[bold green]✅ 12/12 GATES PASSED — PROOF-OF-DONE CERTIFIED[/]")
    else:
        console.print("\n[bold red]⚠️ SOME GATES FAILED[/]")
        sys.exit(1)


@main.command("formal-verify")
def formal_verify_cmd() -> None:
    """Execute mathematical formal verification across all 3 system theorems."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_sentinel.z3_verifier import FormalVerifier
    v = FormalVerifier()
    cert = v.verify_all()

    table = Table(title="PraXis Sentinel — Mathematical Theorem Verification")
    table.add_column("Theorem", style="bold cyan")
    table.add_column("Status", justify="center")
    table.add_column("Proof Invariant", style="dim")

    for th in cert["theorems"]:
        status_str = "[green]✓ PROVEN[/]" if th["passed"] else "[red]✗ UNPROVEN[/]"
        table.add_row(th["name"], status_str, th.get("proof", "")[:60])

    console.print(table)
    if cert["all_theorems_verified"]:
        console.print(f"\n[bold green]✅ ALL {cert['theorems_proven']}/3 THEOREMS MATHEMATICALLY PROVEN[/]")
    else:
        sys.exit(1)


@main.command("swarm")
@click.argument("task", default="Autonomous Multi-Agent Swarm Orchestration")
@click.option("--roles", "-r", multiple=True, help="Specific specialist roles to allocate")
def swarm_cmd(task: str, roles: tuple[str, ...]) -> None:
    """Execute parallel autonomous swarm across worktrees and file locks."""
    sys.path.insert(0, str(PRAXIS_ROOT))
    from swarm_orchestrator import SwarmOrchestrator
    orchestrator = SwarmOrchestrator(repo_root=str(PRAXIS_ROOT))
    selected_roles = list(roles) if roles else None
    res = orchestrator.execute_swarm(task, selected_roles)
    console.print(f"[bold cyan]Swarm Status:[/] {res['status']}")
    console.print(f"[bold green]Gates Verified:[/] {res['gates_passed']}/{res['gates_total']}")
    if not res["merge_verified"]:
        sys.exit(1)


@main.command("ship")
@click.option("--preset", default="all", help="Target cartridge preset or all")
def ship_cmd(preset: str) -> None:
    """Execute the 16-Stage Autonomous Ship Pipeline and write deliverables."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_os.ship_pipeline import run_ship_pipeline
    res = run_ship_pipeline(target_root=str(PRAXIS_ROOT), preset=preset)
    if res["stages_passed"] < res["total_stages"]:
        sys.exit(1)


@main.command("build")
@click.option("--preset", "-p", default="orderix", help="Cartridge preset to build")
@click.option("--objective", "-o", default="Orderix Table Management & Split-Bill Engine", help="Build objective")
def build_cmd(preset: str, objective: str) -> None:
    """Build living software product from domain cartridge."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_forge.product_builder import build_product
    res = build_product(mission_id=f"cli_{preset}", objective=objective, preset=preset)
    console.print(f"[bold green]✓ Synthesized {preset}: {res.get('product_url')}[/bold green]")


@main.command("mcp-stdio")
def mcp_stdio() -> None:
    """Run as MCP stdio server (JSON-RPC 2.0 on stdin/stdout)."""
    sys.path.insert(0, str(PRAXIS_ROOT / "src"))
    from praxis_os.mcp_server import run_stdio_server
    run_stdio_server()


@main.command("desktop")
def desktop_cmd() -> None:
    """Launch PraXis Native Desktop Application."""
    launcher = PRAXIS_ROOT / "config/praxis-desktop-launch.sh"
    if launcher.exists() and os.access(launcher, os.X_OK):
        subprocess.run([str(launcher)])
    else:
        import importlib
        run_desktop = getattr(importlib.import_module("praxis_command.desktop.praxis_desktop"), "main")
        run_desktop()


# Allow: python3 mcp_server.py (called directly for --mcp-stdio mode)
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--mcp-stdio":
        sys.path.insert(0, str(PRAXIS_ROOT / "src"))
        from praxis_os.mcp_server import run_stdio_server
        run_stdio_server()
    else:
        main()
