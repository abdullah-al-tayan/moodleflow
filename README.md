# MoodleFlow

**Live Interactive Demo:** https://abdullah-al-tayan.github.io/moodleflow/

Prototype AI study-planning workflow built and pitched live at the n8n Vienna Xmas Meetup. It pulls upcoming assignment and exam deadlines from a Moodle `.ics` calendar export, sorts them by urgency, and prepares structured input for an automated digest inside n8n.

This repository keeps the setup intentionally lightweight and zero-dependency (Python 3.13 standard library + an importable n8n workflow JSON).

## Architecture

```
Moodle ICS URL / Export
        |
        v
  n8n Schedule Trigger -> HTTP Request -> Code / Python Parser -> LLM Summary -> Digest
```

- `src/parse_moodle_ics.py`: Standalone Python CLI that parses `.ics` `VEVENT` entries, classifies urgency (`overdue`, `due_today`, `urgent`, `soon`, `later`), and outputs Markdown or JSON.
- `workflow/moodleflow_n8n_workflow.json`: Importable n8n workflow template mirroring the meetup prototype pipeline.
- `examples/sample_moodle.ics`: Synthetic university course deadlines for testing.
- `tests/test_parse_moodle_ics.py`: Standard-library `unittest` suite.

## Quick Start

Requires Python 3.10 or newer. No `pip install` needed.

```bash
python src/parse_moodle_ics.py examples/sample_moodle.ics --reference-date 2026-12-24
```

JSON output for automation pipelines:

```bash
python src/parse_moodle_ics.py examples/sample_moodle.ics --reference-date 2026-12-24 --format json
```

## Sample Output

```markdown
# Upcoming Moodle Deadlines (Reference: 2026-12-24)

| Due Date | Days Left | Bucket | Course | Task |
| --- | --- | --- | --- | --- |
| 2026-12-25 | 1 | urgent | Intro to AI | Weekly Quiz 8 |
| 2026-12-27 | 3 | urgent | Python Lab | Assignment 4 - Data Parsing |
| 2027-01-04 | 11 | later | Probability | Problem Set 6 |
```

## Import into n8n

1. Open n8n and choose **Import from File**.
2. Select `workflow/moodleflow_n8n_workflow.json`.
3. Replace the placeholder `MOODLE_ICS_URL` environment variable or URL field with your private calendar export URL (never commit real calendar tokens to Git).
4. Configure your preferred LLM and notification credentials (Email or Telegram).

## Tests

```bash
python -m unittest discover -s tests -v
```

## Notes

All calendar data in `examples/sample_moodle.ics` is synthetic. Do not commit personal Moodle export URLs, authentication tokens, or student identifiers.
