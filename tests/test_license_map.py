import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LICENSE_MAP = ROOT / "docs" / "LICENSE-MAP.md"

URL_RE = re.compile(r"https?://[^\s)|]+")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
REQUIRED_PROJECTS = (
    "N.O.M.A.D.",
    "Cashu",
    "Bitchat",
    "Trail Sense",
    "Organic Maps",
    "Meshtastic",
    "Kiwix",
    "Briar",
    "Reticulum",
)


def _table_rows(markdown: str) -> list[list[str]]:
    rows: list[list[str]] = []
    in_license_table = False
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and "Project" in stripped and "Upstream LICENSE URL" in stripped:
            in_license_table = True
            continue
        if not in_license_table:
            continue
        if not stripped.startswith("|"):
            break
        if re.match(r"^\|\s*:?-{3,}", stripped):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        rows.append(cells)
    return rows


def test_license_map_exists():
    assert LICENSE_MAP.is_file(), "docs/LICENSE-MAP.md is required"


def test_license_map_rows_have_url_and_verified_date():
    text = LICENSE_MAP.read_text(encoding="utf-8")
    rows = _table_rows(text)
    assert rows, "LICENSE-MAP.md must contain a project license table"

    found_projects = []
    for cells in rows:
        assert cells, "empty license-map row"
        project = cells[0]
        found_projects.append(project)
        row_text = " | ".join(cells)
        url_match = URL_RE.search(row_text)
        date_match = DATE_RE.search(row_text)
        assert url_match, f"{project}: missing http(s) upstream LICENSE URL"
        assert date_match, f"{project}: missing YYYY-MM-DD verified date"

    missing = [name for name in REQUIRED_PROJECTS if not any(name in project for project in found_projects)]
    assert not missing, f"LICENSE-MAP.md missing project rows: {missing}"
