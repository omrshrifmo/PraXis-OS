"""PraXis Silicon CLI entry point."""
from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


@click.group()
def main() -> None:
    """PraXis Silicon — Hardware-Software Co-Design Engine."""


@main.command("profile")
def profile_cmd() -> None:
    """Inspect local hardware substrate telemetry."""
    import json

    from praxis_silicon.profiler import HardwareProfiler
    prof = HardwareProfiler.get_profile()
    rss = HardwareProfiler.measure_process_rss()
    console.print(Panel(json.dumps(prof, indent=2), title="Hardware Substrate Profile", border_style="cyan"))
    console.print(f"[bold cyan]Current Process RSS:[/] [green]{rss} MB[/] (Limit: 64 MB)")


@main.command("simulate")
@click.argument("workload", default="FTS5_Vector_Cosine")
@click.option("--ops", default=1000000, help="Number of operations")
def sim_cmd(workload: str, ops: int) -> None:
    """Simulate workload on custom RISC-V hardware coprocessor."""
    from praxis_silicon.simulator import SiliconSimulator
    res = SiliconSimulator.simulate_acceleration(workload, ops)
    console.print(f"[bold cyan]Workload:[/] {res['workload']}")
    console.print(f"[bold cyan]Theoretical Speedup:[/] [green]{res['theoretical_speedup']}[/]")
    console.print(f"[bold cyan]Energy Reduction:[/] [green]{res['energy_reduction_pct']}[/]")


if __name__ == "__main__":
    main()
