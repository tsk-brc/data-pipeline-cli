"""Custom exceptions for dpipe."""


class DpipeError(Exception):
    """Base exception for all dpipe errors."""


class ConfigError(DpipeError):
    """Raised when pipeline configuration is invalid."""


class StepError(DpipeError):
    """Raised when a pipeline step fails during execution."""

    def __init__(self, step_name: str, message: str) -> None:
        self.step_name = step_name
        super().__init__(f"[{step_name}] {message}")


class ReaderError(DpipeError):
    """Raised when input file reading fails."""


class WriterError(DpipeError):
    """Raised when output file writing fails."""
