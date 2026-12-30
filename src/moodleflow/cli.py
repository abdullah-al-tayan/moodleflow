"""Command-line interface for moodleflow."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .ics_parser import parse_moodle_ics
from .planner import filter_deadlines, format_csv, format_json, format_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="moodleflow",
        description="Parse a Moodle .ics export into prioritized study deadlines.",
    )
    parser.add_argument("ics_path", type=Path, help="Path to a .ics calendar file.")
    parser.add_argument(
        "--reference-date",
        type=str,
        default=None,
        help="ISO date (YYYY-MM-DD) used to calculate days left.",
    )
    parser.add_argument(
        "--course",
        type=str,
        default=None,
        help="Filter deadlines to courses matching this text (case-insensitive).",
    )
    parser.add_argument(
        "--within-days",
        type=int,
        default=None,
        help="Only show deadlines due within the next N days.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json", "csv"),
        default="markdown",
        help="Output format.",
    )
    parser.add_argument(
        "--hide-overdue",
        action="store_true",
        help="Exclude deadlines before the reference date.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.ics_path.exists():
        parser.error(f"ICS file not found: {args.ics_path}")

    ref_date = date.fromisoformat(args.reference_date) if args.reference_date else date.today()
    raw_text = args.ics_path.read_text(encoding="utf-8")
    items = parse_moodle_ics(
        raw_text,
        reference_date=ref_date,
        include_overdue=not args.hide_overdue,
    )
    items = filter_deadlines(items, course=args.course, max_days=args.within_days)

    if args.format == "json":
        print(format_json(items, ref_date), end="")
    elif args.format == "csv":
        print(format_csv(items), end="")
    else:
        print(format_markdown(items, ref_date), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
