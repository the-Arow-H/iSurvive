"""North America first-aid pages ported onto Apache-2.0 main after D-01 clearance."""

from __future__ import annotations

import re
from pathlib import Path

from isurvive.catalog import ROOT
from isurvive.offline_export import (
    FIRST_AID_FILES,
    export_offline,
    load_first_aid_citations,
    load_first_aid_pages,
)

FIRST_AID_DIR = ROOT / "docs" / "first-aid"
SOURCES = ROOT / "docs" / "SOURCES-FIRST-AID.md"
BANNED = ("CC BY-SA", "pending-clinical", "LICENSE-CONTENT")
EXT_ASSET = re.compile(
    r"""<(script|link|img|iframe|source|video|audio)\b[^>]*(?:src|href)\s*=\s*["']\s*(?:https?:)?//""",
    re.I,
)
HTTP_URL = re.compile(r"https?://", re.I)
SOURCE_HEADING = re.compile(r"^##\s+(\S+)\s*$", re.M)
REVIEWED_BY = "reviewed_by: Arow Hieronymus (D-01, 2026-12-23)"


def _ported_files() -> list[Path]:
    files = [FIRST_AID_DIR / name for name in FIRST_AID_FILES]
    files.append(SOURCES)
    return files


def _frontmatter_sources(text: str) -> list[str]:
    sources: list[str] = []
    in_sources = False
    for line in text.splitlines():
        if line.strip() == "sources:":
            in_sources = True
            continue
        if in_sources:
            if line.startswith("  - "):
                sources.append(line[4:].strip())
                continue
            break
    return sources


def test_all_first_aid_files_exist():
    assert len(FIRST_AID_FILES) == 8
    assert FIRST_AID_FILES == (
        "read-this-first.md",
        "bleeding.md",
        "hypothermia.md",
        "heat-illness.md",
        "fractures.md",
        "burns.md",
        "bites-stings.md",
        "evacuate.md",
    )
    for name in FIRST_AID_FILES:
        assert (FIRST_AID_DIR / name).is_file(), name
    assert SOURCES.is_file()
    pages = load_first_aid_pages()
    assert len(pages) == 8


def test_every_first_aid_page_has_clearance_banner_and_citations():
    citations = load_first_aid_citations()
    source_ids = set(SOURCE_HEADING.findall(SOURCES.read_text(encoding="utf-8")))
    assert source_ids == set(citations)
    assert "project-disclaimer" not in citations
    for name in FIRST_AID_FILES:
        text = (FIRST_AID_DIR / name).read_text(encoding="utf-8")
        assert "review: clinical-cleared" in text, name
        assert REVIEWED_BY in text, name
        assert "last_reviewed: 2026-12-23" in text, name
        assert "NOT MEDICAL ADVICE" in text, name
        assert text.split("---", 2)[2].lstrip().startswith("> ## NOT MEDICAL ADVICE"), name
        ids = _frontmatter_sources(text)
        assert ids, name
        missing = [source_id for source_id in ids if source_id not in citations]
        assert not missing, f"{name}: {missing}"


def test_first_aid_files_drop_old_licenses_and_draft_phrasing():
    read_first = (FIRST_AID_DIR / "read-this-first.md").read_text(encoding="utf-8")
    assert "2026-12-23" in read_first
    assert "Arow Hieronymus" in read_first
    assert "licensed pharmacist" in read_first
    hypothermia = (FIRST_AID_DIR / "hypothermia.md").read_text(encoding="utf-8")
    assert "still awaiting clinical review" not in hypothermia
    fractures = (FIRST_AID_DIR / "fractures.md").read_text(encoding="utf-8")
    assert "do not straighten a deformed limb; splint in the position found" in fractures
    assert "remote-only last-resort" in fractures
    burns = (FIRST_AID_DIR / "burns.md").read_text(encoding="utf-8")
    assert "five years" in burns
    assert "clinician" in burns.lower()
    for path in _ported_files():
        text = path.read_text(encoding="utf-8")
        assert "NOT MEDICAL ADVICE" in text, path.name
        for banned in BANNED:
            assert banned not in text, f"{path.name} contains {banned}"
        assert "still awaiting clinical review" not in text, path.name


def test_export_offline_bundles_first_aid_without_external_urls(tmp_path):
    out = tmp_path / "isurvive-offline.html"
    result = export_offline(out)
    text = out.read_text(encoding="utf-8")
    assert result.first_aid == 8
    assert "First aid" in text
    assert 'data-tab="firstaid"' in text
    assert "NOT MEDICAL ADVICE" in text
    assert EXT_ASSET.search(text) is None
    assert "cdn." not in text.lower()
    print_css = text.split("@media print", 1)[1].split("</style>", 1)[0]
    assert ".first-aid-notice" in print_css
    assert ".notice" in print_css
    assert "display:block!important" in print_css.replace(" ", "")
    for name in FIRST_AID_FILES:
        assert f"docs/first-aid/{name}" in text
        body = (FIRST_AID_DIR / name).read_text(encoding="utf-8")
        title = next(
            line.split(":", 1)[1].strip()
            for line in body.splitlines()
            if line.startswith("title:")
        )
        assert title in text
        assert "NOT MEDICAL ADVICE" in body
    articles = re.findall(
        r'<article class="doc first-aid[^"]*"[^>]*>.*?</article>',
        text,
        flags=re.S,
    )
    assert len(articles) == 8
    for article in articles:
        assert "NOT MEDICAL ADVICE" in article
        assert HTTP_URL.search(article) is None
        assert "<script" not in article.lower()
    landing = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "first-aid/read-this-first.md" in landing
    assert "SOURCES-FIRST-AID.md" in landing
    assert "D-01 clinical last-look cleared 2026-12-23" in landing
    assert "https://" not in landing
