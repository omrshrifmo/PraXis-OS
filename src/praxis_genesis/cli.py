"""PraXis Genesis CLI entry point."""
from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


@click.group()
def main() -> None:
    """PraXis Genesis — Product Discovery, Validation & Monetization."""


@main.command("spec")
@click.argument("mission")
def spec_cmd(mission: str) -> None:
    """Generate a BMAD-METHOD product specification."""
    import json

    from praxis_genesis.spec_kit import SpecKit
    spec = SpecKit.generate_spec(mission)
    console.print(Panel(json.dumps(spec, indent=2), title=f"BMAD Spec: {mission[:40]}", border_style="cyan"))


@main.command("validate")
@click.argument("name")
@click.option("--market", default="Global B2B Developers", help="Target market")
def validate_cmd(name: str, market: str) -> None:
    """Validate market opportunity and monetization viability."""
    from praxis_genesis.market_validator import MarketValidator
    res = MarketValidator.score_opportunity(name, "", market)
    console.print(f"[bold cyan]Opportunity Score:[/] [green]{res['opportunity_score']}/100[/]")
    console.print(f"[bold cyan]Moat Rating:[/] {res['moat_rating']}")


@main.command("llms-txt")
def llms_txt_cmd() -> None:
    """Output llms.txt discovery manifest."""
    from praxis_genesis.seo_engine import SEOEngine
    console.print(SEOEngine.generate_llms_txt())


if __name__ == "__main__":
    main()
