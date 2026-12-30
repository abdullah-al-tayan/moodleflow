"""Filtering and output formatting for parsed Moodle deadlines."""

from __future__ import annotations

import csv
from dataclasses import asdict
from datetime import date
import io
import json
from typing import Iterable

from .ics_parser import DeadlineItem, classify_urgency

__all__ = [
    "classify_urgency",
    "filter_deadlines",
    "format_markdown",
    "format_json",
    "format_csv",
]


def filter_deadlines(
    items: Iterable[DeadlineItem],
    course: str | None = None,
    max_days: int | None = None,
) -> list[DeadlineItem]:
    """Filter deadlines by case-insensitive course substring and/or day horizon."""
    course_q = course.strip().lower() if course else ""
    out: list[DeadlineItem] = []
    for item in items:
        if course_q and course_q not in item.course.lower():
            continue
        if max_days is not None and item.days_left > max_days:
            continue
        out.append(item)
    return out


def format_markdown(items: Iterable[DeadlineItem], reference_date: date) -> str:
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
    item_list = [asdict(item) for item in items]
    payload = {
        "reference_date": reference_date.isoformat(),
        "count": len(item_list),
        "deadlines": item_list,
    }
    return json.dumps(payload, indent=2) + "\n"


def format_csv(items: Iterable[DeadlineItem]) -> str:
    buf = io.StringIO()
    cols = ("due_date", "days_left", "bucket", "course", "summary", "description")
    writer = csv.DictWriter(buf, fieldnames=cols)
    writer.writeheader()
    for item in items:
        writer.writerow(asdict(item))
    return buf.getvalue()
