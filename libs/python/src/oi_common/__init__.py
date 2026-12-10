"""Shared building blocks for open-insurance Python services."""

from importlib.metadata import version

__version__: str = version("open-insurance-common")
__all__ = ["__version__"]
