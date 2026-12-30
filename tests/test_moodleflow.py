"""Additional tests for modular moodleflow package, filters, and CSV output."""

from __future__ import annotations

from datetime import date
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from moodleflow.ics_parser import parse_moodle_ics
from moodleflow.planner import filter_deadlines, format_csv, format_json


class TestMoodleFlowFilters(unittest.TestCase):
    def setUp(self) -> None:
        raw = (ROOT / "examples" / "sample_moodle.ics").read_text(encoding="utf-8")
        self.items = parse_moodle_ics(raw, reference_date=date(2026, 12, 24))

    def test_course_filter_case_insensitive(self) -> None:
        only_python = filter_deadlines(self.items, course="python")
        self.assertTrue(only_python)
        self.assertTrue(all("python" in item.course.lower() for item in only_python))

    def test_horizon_filter(self) -> None:
        soon = filter_deadlines(self.items, max_days=3)
        self.assertTrue(all(item.days_left <= 3 for item in soon))

    def test_csv_and_json_output(self) -> None:
        csv_out = format_csv(self.items)
        self.assertIn("due_date,days_left,bucket,course,summary,description", csv_out)
        json_out = format_json(self.items, date(2026, 12, 24))
        self.assertIn('"deadlines"', json_out)


if __name__ == "__main__":
    unittest.main()
