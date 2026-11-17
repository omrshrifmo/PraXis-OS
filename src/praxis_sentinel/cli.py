"""PraXis Sentinel CLI entry point."""
from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

console = Console()


@click.group()
def main() -> None:
    """PraXis Sentinel — Assurance, Security & Proof-of-Done."""


@main.command("audit")
@click.option("--project-root", default="/home/omrshrifmo/PraXis-OS", help="Root of project")
def audit_cmd(project_root: str) -> None:
    """Run all 12 Gates of the Proof-of-Done engine."""
    from praxis_sentinel.gates import ProofOfDone
    sentinel = ProofOfDone()
    results = sentinel.run_all_gates(project_root=project_root)

    table = Table(title="PraXis Sentinel — 12-Gate Proof-of-Done Audit")
    table.add_column("Gate", justify="center", style="cyan")
    table.add_column("Name", style="white")
    table.add_column("Score", justify="right")
    table.add_column("Status", justify="center")
    table.add_column("Details", style="dim")

    all_passed = True
    for r in results:
        passed = r.passed
        if not passed:
            all_passed = False
        status_str = "[green]PASS[/]" if passed else "[red]FAIL[/]"
        table.add_row(f"#{r.gate_id}", r.name, f"{int(r.score * 100)}%", status_str, r.details[:50])

    console.print(table)
    if all_passed:
        console.print("\n[bold green]✓ ALL 12 GATES PASSED — RELEASE CERTIFIED[/]")
    else:
        console.print("\n[bold red]✗ GATES FAILED — RELEASE BLOCKED[/]")


@main.command("lint")
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--lang", default="en", type=click.Choice(["en", "ar"]))
def lint_cmd(file_path: str, lang: str) -> None:
    """Check text or markdown file against Brand Voice constraints."""
    from praxis_sentinel.brand_linter import lint_text
    with open(file_path, encoding="utf-8") as f:
        content = f.read()
    violations = lint_text(content, lang=lang)
    if violations:
        console.print(f"[bold red]Found {len(violations)} Brand Voice violations in {file_path}:[/]")
        for v in violations:
            console.print(f"  Line {v['line']}: [yellow]{v['word']}[/] -> {v['suggestion']}")
    else:
        console.print(f"[bold green]✓ {file_path} passes Brand Voice guidelines.[/]")


if __name__ == "__main__":
    main()
