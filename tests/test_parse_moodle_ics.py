"""Unit tests for parse_moodle_ics."""

from datetime import date
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from parse_moodle_ics import (  # noqa: E402
    classify_urgency,
    format_json,
    format_markdown,
    parse_moodle_ics,
    unfold_ics_lines,
)

SAMPLE_ICS = Path(__file__).resolve().parent.parent / "examples" / "sample_moodle.ics"


class TestParseMoodleICS(unittest.TestCase):
    def test_unfold_lines(self) -> None:
        raw = "DESCRIPTION:Hello\r\n  world\r\nSUMMARY:Test\r\n"
        self.assertEqual(
            unfold_ics_lines(raw),
            ["DESCRIPTION:Hello world", "SUMMARY:Test", ""],
        )

    def test_classify_urgency(self) -> None:
        self.assertEqual(classify_urgency(-1), "overdue")
        self.assertEqual(classify_urgency(0), "due_today")
        self.assertEqual(classify_urgency(2), "urgent")
        self.assertEqual(classify_urgency(5), "soon")
        self.assertEqual(classify_urgency(12), "later")

    def test_parse_and_sort_sample(self) -> None:
        raw = SAMPLE_ICS.read_text(encoding="utf-8")
        items = parse_moodle_ics(raw, reference_date=date(2026, 12, 24))
        self.assertEqual(len(items), 4)
        self.assertEqual(items[0].summary, "Reading Note 2")
        self.assertEqual(items[0].bucket, "overdue")
        self.assertEqual(items[1].summary, "Weekly Quiz 8")
        self.assertEqual(items[1].days_left, 1)
        self.assertEqual(items[2].summary, "Assignment 4 - Data Parsing")
        self.assertIn("calendar exports", items[2].description)
        self.assertEqual(items[3].course, "Probability")

    def test_hide_overdue(self) -> None:
        raw = SAMPLE_ICS.read_text(encoding="utf-8")
        items = parse_moodle_ics(
            raw,
            reference_date=date(2026, 12, 24),
            include_overdue=False,
        )
        self.assertEqual(len(items), 3)
        self.assertTrue(all(item.days_left >= 0 for item in items))

    def test_malformed_and_empty_blocks_ignored(self) -> None:
        raw = (
            "BEGIN:VCALENDAR\n"
            "BEGIN:VEVENT\n"
            "SUMMARY:No date event\n"
            "END:VEVENT\n"
            "BEGIN:VEVENT\n"
            "DTSTART:BADDATE\n"
            "SUMMARY:Invalid date\n"
            "END:VEVENT\n"
            "END:VCALENDAR\n"
        )
        items = parse_moodle_ics(raw, reference_date=date(2026, 12, 24))
        self.assertEqual(items, [])

    def test_format_markdown_and_json(self) -> None:
        ref = date(2026, 12, 24)
        items = parse_moodle_ics(SAMPLE_ICS.read_text(encoding="utf-8"), reference_date=ref)

        md = format_markdown(items, ref)
        self.assertIn("| 2026-12-25 | 1 | urgent | Intro to AI | Weekly Quiz 8 |", md)

        parsed_json = json.loads(format_json(items, ref))
        self.assertEqual(parsed_json["count"], 4)
        self.assertEqual(parsed_json["reference_date"], "2026-12-24")

    def test_empty_markdown_message(self) -> None:
        md = format_markdown([], date(2026, 12, 24))
        self.assertIn("No deadlines found.", md)


if __name__ == "__main__":
    unittest.main()
