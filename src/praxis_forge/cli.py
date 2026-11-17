"""PraXis Forge CLI entry point."""
from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

console = Console()


@click.group()
def main() -> None:
    """PraXis Forge — Engineering & Multi-Agent Swarm Construction."""


@main.command("genomes")
def list_genomes() -> None:
    """List all 22 Subagent Genomes."""
    from praxis_forge.genomes import GENOMES
    table = Table(title="PraXis Forge — 22 Subagent Genomes")
    table.add_column("Key", style="cyan")
    table.add_column("Role", style="white")
    table.add_column("Model Preference", style="dim")
    table.add_column("Max RAM", justify="right")

    for key, data in GENOMES.items():
        table.add_row(key, data["role"], data.get("model_preference", "default"), f"{data.get('max_ram_mb', 64)} MB")
    console.print(table)


@main.command("engines")
def list_engines() -> None:
    """Check availability of the 10 Peer Coding Engines."""
    from praxis_forge.peer_engines import PEER_ENGINES, check_available
    avail = check_available()
    table = Table(title="PraXis Forge — 10 Peer Coding Engines")
    table.add_column("Engine", style="cyan")
    table.add_column("Binary", style="white")
    table.add_column("Available", justify="center")

    for name, data in PEER_ENGINES.items():
        is_avail = avail.get(name, False)
        status = "[green]✓ Installed[/]" if is_avail else "[dim]Not in PATH[/]"
        table.add_row(name, data["binary"], status)
    console.print(table)


if __name__ == "__main__":
    main()
