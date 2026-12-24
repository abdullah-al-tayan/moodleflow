"""Parse Moodle .ics calendar exports into sorted study deadline summaries."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import date, datetime
import json
from pathlib import Path
import re
from typing import Iterable


@dataclass(frozen=True)
class DeadlineItem:
    summary: str
    due_date: str
    course: str
    description: str
    days_left: int
    bucket: str


def unfold_ics_lines(raw_text: str) -> list[str]:
    """Join RFC 5545 folded continuation lines beginning with space or tab."""
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    unfolded: list[str] = []
    for line in normalized.split("\n"):
        if line.startswith((" ", "\t")) and unfolded:
            unfolded[-1] += line[1:]
        else:
            unfolded.append(line)
    return unfolded


def parse_ics_date(value: str) -> date | None:
    """Parse common ICS DATE or DATE-TIME strings (YYYYMMDD or YYYYMMDDTHHMMSSZ)."""
    cleaned = value.strip()
    if len(cleaned) >= 8 and cleaned[:8].isdigit():
        try:
            return datetime.strptime(cleaned[:8], "%Y%m%d").date()
        except ValueError:
            return None
    return None


def classify_urgency(days_left: int) -> str:
    """Map days remaining to a simple study urgency bucket."""
    if days_left < 0:
        return "overdue"
    if days_left == 0:
        return "due_today"
    if days_left <= 3:
        return "urgent"
    if days_left <= 7:
        return "soon"
    return "later"


def _unescape_ics_text(value: str) -> str:
    return (
        value.replace("\\n", " ")
        .replace("\\,", ",")
        .replace("\\;", ";")
        .replace("\\\\", "\\")
        .strip()
    )


def parse_moodle_ics(
    raw_text: str,
    reference_date: date | None = None,
    include_overdue: bool = True,
) -> list[DeadlineItem]:
    """Extract VEVENT blocks from ICS text and return deadlines sorted by due date."""
    ref = reference_date or date.today()
    lines = unfold_ics_lines(raw_text)

    events: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for line in lines:
        stripped = line.strip()
        if stripped == "BEGIN:VEVENT":
            current = {}
            continue
        if stripped == "END:VEVENT":
            if current is not None:
                events.append(current)
            current = None
            continue
        if current is None or ":" not in line:
            continue

        left, value = line.split(":", 1)
        field_name = re.split(r"[;]", left, maxsplit=1)[0].strip().upper()
        if field_name in {"SUMMARY", "DTSTART", "DTEND", "CATEGORIES", "DESCRIPTION"}:
            current[field_name] = value.strip()

    items: list[DeadlineItem] = []
    for event in events:
        summary = _unescape_ics_text(event.get("SUMMARY", ""))
        date_raw = event.get("DTSTART") or event.get("DTEND", "")
        due = parse_ics_date(date_raw)
        if not summary or due is None:
            continue

        days_left = (due - ref).days
        if not include_overdue and days_left < 0:
            continue

        course = _unescape_ics_text(event.get("CATEGORIES", "")) or "General"
        description = _unescape_ics_text(event.get("DESCRIPTION", ""))
        items.append(
            DeadlineItem(
                summary=summary,
                due_date=due.isoformat(),
                course=course,
                description=description,
                days_left=days_left,
                bucket=classify_urgency(days_left),
            )
        )

    items.sort(key=lambda item: (item.due_date, item.course.lower(), item.summary.lower()))
    return items


def format_markdown(items: Iterable[DeadlineItem], reference_date: date) -> str:
    """Render deadline items as a concise Markdown table."""
    item_list = list(items)
    header = f"# Upcoming Moodle Deadlines (Reference: {reference_date.isoformat()})\n"
    if not item_list:
        return header + "\nNo deadlines found.\n"

    rows = [
        "| Due Date | Days Left | Bucket | Course | Task |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in item_list:
        rows.append(
            f"| {item.due_date} | {item.days_left} | {item.bucket} | {item.course} | {item.summary} |"
        )
    return header + "\n" + "\n".join(rows) + "\n"


def format_json(items: Iterable[DeadlineItem], reference_date: date) -> str:
    """Render deadline items as structured JSON."""
    payload = {
        "reference_date": reference_date.isoformat(),
        "count": 0,
        "deadlines": [asdict(item) for item in items],
    }
    payload["count"] = len(payload["deadlines"])
    return json.dumps(payload, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Parse a Moodle .ics export into prioritized study deadlines."
    )
    parser.add_argument("ics_path", type=Path, help="Path to a .ics calendar file.")
    parser.add_argument(
        "--reference-date",
        type=str,
        default=None,
        help="ISO date (YYYY-MM-DD) used to calculate days left. Defaults to today.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format.",
    )
    parser.add_argument(
        "--hide-overdue",
        action="store_true",
        help="Exclude deadlines before the reference date.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if not args.ics_path.exists():
        parser.error(f"ICS file not found: {args.ics_path}")

    ref_date = date.fromisoformat(args.reference_date) if args.reference_date else date.today()
    raw_text = args.ics_path.read_text(encoding="utf-8")
    items = parse_moodle_ics(
        raw_text,
        reference_date=ref_date,
        include_overdue=not args.hide_overdue,
    )

    if args.format == "json":
        print(format_json(items, ref_date), end="")
    else:
        print(format_markdown(items, ref_date), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
