# moodleflow

Small tool for turning messy Moodle `.ics` calendar exports into a sorted list of upcoming deadlines. I built it to keep track of my JKU coursework without manually checking every course page.

Live browser version: https://abdullah-al-tayan.github.io/moodleflow/

## What it does

- Reads `.ics` files including RFC 5545 folded continuation lines.
- Groups assignments and exams by urgency (`overdue`, `due_today`, `urgent`, `soon`, `later`).
- Filters by course name (`--course`) or day horizon (`--within-days`).
- Prints Markdown tables, JSON, or CSV.
- Includes an importable n8n workflow template (`workflow/moodleflow_n8n_workflow.json`).

## Quick start

Requires Python 3.10 or newer. No external packages needed.

```bash
python3 src/parse_moodle_ics.py examples/sample_moodle.ics --reference-date 2026-12-24
python3 src/parse_moodle_ics.py examples/sample_moodle.ics --reference-date 2026-12-24 --course python --format csv
python3 src/parse_moodle_ics.py examples/sample_moodle.ics --reference-date 2026-12-24 --within-days 7 --format json
```

## Project layout

- `src/moodleflow/ics_parser.py`: RFC 5545 unfolding, date parsing, and `VEVENT` extraction.
- `src/moodleflow/planner.py`: filtering and Markdown/JSON/CSV formatting.
- `src/moodleflow/cli.py`: `argparse` command-line interface.
- `src/parse_moodle_ics.py`: compatibility wrapper so older commands still work.
- `docs/index.html`: static browser demo hosted via GitHub Pages.
- `examples/sample_moodle.ics`: synthetic sample calendar (never commit private Moodle export URLs).
- `tests/`: `unittest` suite.

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

## Known limitations and notes

- Dates are truncated to calendar day (`YYYYMMDD`) instead of converting timezones, so late-night `23:59 CET` deadlines saved as UTC can shift by one day near midnight.
- Recurring events (`RRULE`) are not expanded yet.
