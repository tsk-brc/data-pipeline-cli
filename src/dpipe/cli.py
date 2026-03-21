"""CLI entry point for dpipe."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from dpipe import __version__
from dpipe.config import load_config
from dpipe.exceptions import DpipeError
from dpipe.pipeline import Pipeline

app = typer.Typer(help="dpipe - declarative data processing pipelines")
console = Console()

ConfigPath = Annotated[Path, typer.Argument(help="Path to pipeline YAML config")]


@app.command()
def run(
    config_path: ConfigPath,
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate without executing"),  # noqa: B008
) -> None:
    """Run a pipeline defined in a YAML config file."""
    try:
        config = load_config(config_path)
        pipeline = Pipeline(config)
        pipeline.run(dry_run=dry_run)
    except DpipeError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1) from None


@app.command()
def validate(config_path: ConfigPath) -> None:
    """Validate a pipeline config without running it."""
    try:
        config = load_config(config_path)
        Pipeline(config)  # builds steps, validates types
        console.print(f"[bold green]Valid:[/bold green] {config.name} ({len(config.steps)} steps)")
    except DpipeError as e:
        console.print(f"[bold red]Invalid:[/bold red] {e}")
        raise typer.Exit(code=1) from None


@app.command()
def init(
    output: Annotated[Path, typer.Argument(help="Output path for sample config")] = Path(
        "pipeline.yml"
    ),
) -> None:
    """Generate a sample pipeline config file."""
    if output.exists():
        console.print(f"[bold red]Error:[/bold red] {output} already exists")
        raise typer.Exit(code=1)

    sample = """\
name: sample-pipeline
description: "Sample data processing pipeline"
steps:
  - type: read_csv
    params:
      path: input.csv

  - type: filter_rows
    params:
      condition: "amount > 0"

  - type: select_columns
    params:
      columns: [id, name, amount]

  - type: sort
    params:
      by: amount
      ascending: false

  - type: write_csv
    params:
      path: output.csv
"""
    output.write_text(sample, encoding="utf-8")
    console.print(f"[bold green]Created:[/bold green] {output}")


@app.command()
def version() -> None:
    """Show the dpipe version."""
    console.print(f"dpipe {__version__}")


if __name__ == "__main__":
    app()
