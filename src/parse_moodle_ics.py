"""Backwards-compatible entry point delegating to the moodleflow package."""

from __future__ import annotations

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from moodleflow.cli import build_parser, main
from moodleflow.ics_parser import (
    DeadlineItem,
    classify_urgency,
    parse_ics_date,
    parse_moodle_ics,
    unfold_ics_lines,
)
from moodleflow.planner import filter_deadlines, format_csv, format_json, format_markdown

__all__ = [
    "DeadlineItem",
    "unfold_ics_lines",
    "parse_ics_date",
    "classify_urgency",
    "parse_moodle_ics",
    "filter_deadlines",
    "format_markdown",
    "format_json",
    "format_csv",
    "build_parser",
    "main",
]

if __name__ == "__main__":
    raise SystemExit(main())
