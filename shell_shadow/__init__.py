"""shell-shadow-audit package."""

from .detector import DEFAULT_WATCH, format_text, scan, scan_path, scan_startup

__all__ = [
    "DEFAULT_WATCH",
    "format_text",
    "scan",
    "scan_path",
    "scan_startup",
]
