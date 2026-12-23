"""figprep — Journal Figure Preflight, Colorblind Simulator & Publication Formatter."""
from .journals import JOURNALS, JournalSpec, get_journal
from .core import (
    PreflightReport,
    check_figure,
    format_figure,
    simulate_colorblind,
    create_colorblind_sheet,
    compose_panels,
)

__version__ = "0.1.0"
__all__ = [
    "JOURNALS",
    "JournalSpec",
    "get_journal",
    "PreflightReport",
    "check_figure",
    "format_figure",
    "simulate_colorblind",
    "create_colorblind_sheet",
    "compose_panels",
]
