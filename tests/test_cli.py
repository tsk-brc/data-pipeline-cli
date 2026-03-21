"""Tests for the CLI interface."""

from pathlib import Path

from typer.testing import CliRunner

from dpipe.cli import app

runner = CliRunner()


class TestRunCommand:
    def test_run_with_valid_config(self, sample_pipeline_yml: Path) -> None:
        result = runner.invoke(app, ["run", str(sample_pipeline_yml)])
        assert result.exit_code == 0
        assert "Done" in result.output

    def test_run_dry_run(self, sample_pipeline_yml: Path) -> None:
        result = runner.invoke(app, ["run", str(sample_pipeline_yml), "--dry-run"])
        assert result.exit_code == 0
        assert "validated" in result.output.lower() or "Dry Run" in result.output

    def test_run_missing_config(self, tmp_path: Path) -> None:
        result = runner.invoke(app, ["run", str(tmp_path / "missing.yml")])
        assert result.exit_code == 1


class TestValidateCommand:
    def test_validate_valid(self, sample_pipeline_yml: Path) -> None:
        result = runner.invoke(app, ["validate", str(sample_pipeline_yml)])
        assert result.exit_code == 0
        assert "Valid" in result.output

    def test_validate_invalid(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.yml"
        bad.write_text("name: x\nsteps: []")
        result = runner.invoke(app, ["validate", str(bad)])
        assert result.exit_code == 1


class TestInitCommand:
    def test_creates_sample_file(self, tmp_path: Path) -> None:
        out = tmp_path / "new_pipeline.yml"
        result = runner.invoke(app, ["init", str(out)])
        assert result.exit_code == 0
        assert out.exists()
        assert "read_csv" in out.read_text()

    def test_refuses_overwrite(self, tmp_path: Path) -> None:
        out = tmp_path / "existing.yml"
        out.write_text("already here")
        result = runner.invoke(app, ["init", str(out)])
        assert result.exit_code == 1


class TestVersionCommand:
    def test_shows_version(self) -> None:
        result = runner.invoke(app, ["version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output
