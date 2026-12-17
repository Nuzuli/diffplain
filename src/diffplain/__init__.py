"""diffplain: explain the difference between two texts in plain language."""

from diffplain.core import Change, DiffReport, analyze, render

__version__ = "0.1.0"
__all__ = ["Change", "DiffReport", "__version__", "analyze", "render"]
