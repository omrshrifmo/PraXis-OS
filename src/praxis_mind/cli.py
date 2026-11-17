"""PraXis Mind CLI entry point."""
from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

console = Console()


@click.group()
def main() -> None:
    """PraXis Mind — Reasoning and Routing Engine."""


@main.command("route")
@click.argument("task")
@click.option("--tier", type=int, default=None, help="Target tier (0-4)")
def route_cmd(task: str, tier: int | None) -> None:
    """Route a task through the Bifrost fabric."""
    from praxis_mind.router import BifrostRouter
    router = BifrostRouter()
    res = router.route_request(task, requested_tier=tier)
    console.print(f"[bold cyan]Selected Route:[/] {res}")


@main.command("search")
@click.argument("query")
def search_cmd(query: str) -> None:
    """Search knowledge base and memory vault."""
    from praxis_mind.vault import KnowledgeVault
    vault = KnowledgeVault()
    results = vault.search_skills(query)
    table = Table(title=f"Vault Results for '{query}'")
    table.add_column("Source", style="cyan")
    table.add_column("Title", style="white")
    table.add_column("Score", justify="right")
    for r in results:
        table.add_row(r["source"], r["title"], str(r["score"]))
    console.print(table)


if __name__ == "__main__":
    main()
