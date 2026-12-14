"""Project-wide settings for POGC ROV Survey."""

from pathlib import Path

PROJECT_NAME = "POGC ROV SURVEY"
START_POINT = "SPD3"
END_POINT = "Asaluyeh"
FIELD_ENGINEER = "Alidadi"

TOTAL_PROJECT = 3066.0

# Store the JSON file beside main.py, not inside the source packages.
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "rov_progress.json"

REPORT_PLACEHOLDER = "Your report will appear here..."
