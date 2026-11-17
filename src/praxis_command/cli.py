"""PraXis Command CLI entry point."""
from __future__ import annotations

import os
import subprocess

import click
from rich.console import Console

console = Console()


@click.group()
def main() -> None:
    """PraXis Command — Control Plane."""


@main.command("server")
@click.option("--port", default=8420, help="Server port")
def server_cmd(port: int) -> None:
    """Start the PraXis Command HTTP/WebSocket server."""
    os.environ["PRAXIS_PORT"] = str(port)
    server_py = os.path.join(os.path.dirname(__file__), "server.py")
    subprocess.run(["python3", server_py])


@main.command("desktop")
def desktop_cmd() -> None:
    """Launch the PraXis Command desktop application."""
    desktop_py = os.path.join(os.path.dirname(__file__), "desktop", "praxis_desktop.py")
    subprocess.run(["python3", desktop_py])


if __name__ == "__main__":
    main()
