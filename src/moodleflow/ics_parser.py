"""RFC 5545 .ics parser tailored to Moodle calendar exports."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import re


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


def _unescape_ics_text(value: str) -> str:
    return (
        value.replace("\\n", " ")
        .replace("\\,", ",")
        .replace("\\;", ";")
        .replace("\\\\", "\\")
        .strip()
    )


def classify_urgency(days_left: int) -> str:
    if days_left < 0:
        return "overdue"
    if days_left == 0:
        return "due_today"
    if days_left <= 3:
        return "urgent"
    if days_left <= 7:
        return "soon"
    return "later"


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
