"""Pipeline execution engine."""

import pandas as pd
from rich.console import Console
from rich.table import Table

from dpipe.config import PipelineConfig
from dpipe.exceptions import DpipeError, StepError
from dpipe.steps import STEP_REGISTRY
from dpipe.steps.base import BaseStep

console = Console()


class Pipeline:
    """Execute a sequence of steps defined in a PipelineConfig."""

    def __init__(self, config: PipelineConfig) -> None:
        self.config = config
        self._steps = self._build_steps()

    def _build_steps(self) -> list[BaseStep]:
        steps: list[BaseStep] = []
        for i, step_cfg in enumerate(self.config.steps):
            cls = STEP_REGISTRY.get(step_cfg.type)
            if cls is None:
                available = ", ".join(sorted(STEP_REGISTRY.keys()))
                raise DpipeError(
                    f"Unknown step type '{step_cfg.type}' at index {i}. Available: {available}"
                )
            steps.append(cls(step_cfg.params))
        return steps

    def run(self, dry_run: bool = False) -> pd.DataFrame:
        """Run the pipeline and return the final DataFrame."""
        console.print(f"\n[bold]Pipeline:[/bold] {self.config.name}")
        if self.config.description:
            console.print(f"  {self.config.description}\n")

        if dry_run:
            return self._dry_run()

        df = pd.DataFrame()
        total = len(self._steps)

        for i, step in enumerate(self._steps, 1):
            prefix = f"  [{i}/{total}]"
            try:
                rows_before = len(df)
                df = step.run(df)
                rows_after = len(df)
                self._print_step_result(prefix, step.name, rows_before, rows_after)
            except StepError:
                raise
            except Exception as e:
                raise StepError(step.name, str(e)) from e

        console.print(f"\n[bold green]Done.[/bold green] {len(df)} rows in final output.\n")
        return df

    def _dry_run(self) -> pd.DataFrame:
        """Validate the pipeline without executing steps."""
        table = Table(title="Dry Run - Step Validation")
        table.add_column("#", width=4)
        table.add_column("Step", min_width=20)
        table.add_column("Params")
        table.add_column("Status")

        for i, step in enumerate(self._steps, 1):
            param_str = ", ".join(f"{k}={v}" for k, v in step.params.items())
            table.add_row(str(i), step.name, param_str or "-", "[green]OK[/green]")

        console.print(table)
        console.print("\n[bold green]All steps validated.[/bold green]\n")
        return pd.DataFrame()

    def _print_step_result(self, prefix: str, name: str, rows_before: int, rows_after: int) -> None:
        diff = rows_after - rows_before
        if diff == 0 and rows_before > 0:
            detail = f"{rows_after} rows"
        elif rows_before == 0:
            detail = f"{rows_after} rows loaded"
        elif diff < 0:
            detail = f"{rows_after} rows (dropped {abs(diff)})"
        else:
            detail = f"{rows_after} rows (+{diff})"
        console.print(f"{prefix} {name} [dim]... {detail}[/dim]")
