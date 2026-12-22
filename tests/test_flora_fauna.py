"""North America flora and fauna field cards ported onto Apache-2.0 main."""

from __future__ import annotations

import re
from pathlib import Path

from isurvive.catalog import ROOT
from isurvive.offline_export import (
    FAUNA_FILES,
    FLORA_FILES,
    export_offline,
    load_field_cards,
    load_flora_fauna_citations,
)

FLORA_DIR = ROOT / "docs" / "flora"
FAUNA_DIR = ROOT / "docs" / "fauna"
SOURCES = ROOT / "docs" / "SOURCES-FLORA-FAUNA.md"
LICENSE_STRINGS = ("CC BY-SA", "MIT")
EXT_ASSET = re.compile(
    r"""<(script|link|img|iframe|source|video|audio)\b[^>]*(?:src|href)\s*=\s*["']\s*(?:https?:)?//""",
    re.I,
)
HTTP_URL = re.compile(r"https?://", re.I)
SOURCE_HEADING = re.compile(r"^##\s+(\S+)\s*$", re.M)


def _ported_files() -> list[Path]:
    files = [FLORA_DIR / name for name in FLORA_FILES]
    files.extend(FAUNA_DIR / name for name in FAUNA_FILES)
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


def test_all_flora_and_fauna_files_exist():
    assert len(FLORA_FILES) == 16
    assert "rules.md" in FLORA_FILES
    assert len(FAUNA_FILES) == 6
    for name in FLORA_FILES:
        assert (FLORA_DIR / name).is_file(), name
    for name in FAUNA_FILES:
        assert (FAUNA_DIR / name).is_file(), name
    assert SOURCES.is_file()
    flora = load_field_cards("flora")
    fauna = load_field_cards("fauna")
    assert len(flora) == 16
    assert len(fauna) == 6


def test_every_plant_card_has_deadly_lookalike_and_valid_citations():
    citations = load_flora_fauna_citations()
    source_ids = set(SOURCE_HEADING.findall(SOURCES.read_text(encoding="utf-8")))
    assert source_ids == set(citations)
    plant_cards = [name for name in FLORA_FILES if name != "rules.md"]
    assert len(plant_cards) == 15
    for name in plant_cards:
        text = (FLORA_DIR / name).read_text(encoding="utf-8")
        assert "DEADLY LOOK-ALIKES" in text, name
        assert "single identification" in text.lower(), name
        ids = _frontmatter_sources(text)
        assert ids, name
        missing = [source_id for source_id in ids if source_id not in citations]
        assert not missing, f"{name}: {missing}"
    for name in ("rules.md", *FAUNA_FILES):
        folder = FLORA_DIR if name == "rules.md" else FAUNA_DIR
        ids = _frontmatter_sources((folder / name).read_text(encoding="utf-8"))
        assert ids, name
        missing = [source_id for source_id in ids if source_id not in citations]
        assert not missing, f"{name}: {missing}"


def test_ported_files_keep_safety_warnings_and_drop_old_licenses():
    rules = (FLORA_DIR / "rules.md").read_text(encoding="utf-8")
    assert "Never eat a wild plant on a single identification" in rules
    assert "does not cover mushrooms" in rules
    trapping = (FAUNA_DIR / "trapping-legality.md").read_text(encoding="utf-8")
    assert "hunting" in trapping.lower()
    fish = (FAUNA_DIR / "fish.md").read_text(encoding="utf-8")
    assert "license" in fish.lower()
    for path in _ported_files():
        text = path.read_text(encoding="utf-8")
        assert "NOT MEDICAL ADVICE" in text, path.name
        for banned in LICENSE_STRINGS:
            assert banned not in text, f"{path.name} contains {banned}"


def test_export_offline_bundles_flora_fauna_without_external_urls(tmp_path):
    out = tmp_path / "isurvive-offline.html"
    result = export_offline(out)
    text = out.read_text(encoding="utf-8")
    assert result.flora == 16
    assert result.fauna == 6
    assert "Flora &amp; Fauna" in text
    assert "Never eat a wild plant on a single identification" in text
    assert "does not cover mushrooms" in text
    assert "Check local hunting, fishing, and trapping laws" in text
    assert 'data-tab="field"' in text
    assert 'id="q"' in text
    assert "article.doc" in text
    assert EXT_ASSET.search(text) is None
    assert "cdn." not in text.lower()
    for name in FLORA_FILES:
        assert f"docs/flora/{name}" in text
        body = (FLORA_DIR / name).read_text(encoding="utf-8")
        title = next(
            line.split(":", 1)[1].strip()
            for line in body.splitlines()
            if line.startswith("title:")
        )
        assert title in text
    for name in FAUNA_FILES:
        assert f"docs/fauna/{name}" in text
    articles = re.findall(
        r'<article class="doc (?:flora|fauna)[^"]*"[^>]*>.*?</article>',
        text,
        flags=re.S,
    )
    assert len(articles) == 22
    for article in articles:
        assert HTTP_URL.search(article) is None
        assert "<script" not in article.lower()
    landing = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "Flora &amp; Fauna" in landing
    assert "flora/rules.md" in landing
    assert "fauna/cooking.md" in landing
    assert "SOURCES-FLORA-FAUNA.md" in landing
    assert "https://" not in landing
