"""Offline HTML exporter: self-contained guide, banners, and hash checks."""

from __future__ import annotations

import hashlib
import html
import re
import shutil
from pathlib import Path

import pytest

from isurvive.biomes import load_biomes
from isurvive.catalog import ROOT
from isurvive.cli import main
from isurvive.markdown_html import markdown_to_html
from isurvive.offline_export import DISCLOSURE, ExportError, export_offline
from isurvive.simulators.knowledge_loader import KNOWLEDGE_DIR, KnowledgeTamperError

KNOWLEDGE_NAMES = (
    "comms.md",
    "emergency.md",
    "food.md",
    "kit-assembly.md",
    "navigation.md",
    "power-compute.md",
    "repair.md",
    "shelter.md",
    "signaling.md",
    "water.md",
    "weather.md",
)
EXT_ASSET = re.compile(
    r"""<(script|link|img|iframe|source|video|audio)\b[^>]*(?:src|href)\s*=\s*["']\s*(?:https?:)?//""",
    re.I,
)
FONT_HTTP = re.compile(r"""<(?:link|style)[^>]*(?:font|stylesheet)[^>]*https?://""", re.I)
LIVE_STRIPE = re.compile(r"https://(?:buy|checkout)\.stripe\.com/\S+", re.I)


def _copy_knowledge(tmp_path: Path) -> Path:
    dest = tmp_path / "knowledge"
    shutil.copytree(KNOWLEDGE_DIR, dest)
    return dest


def test_markdown_keeps_banner_and_table():
    html = markdown_to_html(
        "> ## NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY\n"
        "> Keep the banner.\n\n"
        "| Place | Declination |\n"
        "|---|---|\n"
        "| Asheville | 7.0 W |\n"
    )
    assert "NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY" in html
    assert "<table>" in html
    assert "Asheville" in html


def test_export_offline_writes_self_contained_html(tmp_path):
    out = tmp_path / "isurvive-offline.html"
    result = export_offline(out)
    text = out.read_text(encoding="utf-8")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()

    assert result.modules == 11
    assert result.biomes == 12
    assert result.bytes == out.stat().st_size
    assert result.sha256 == digest
    assert text.startswith("<!doctype html>")
    assert "NOT MEDICAL ADVICE" in text
    assert DISCLOSURE in text
    assert "ISV-PD-PANEL" in text
    assert "$134.99" in text
    assert "WMM2025" in text
    assert "<style>" in text
    assert "<script>" in text
    assert EXT_ASSET.search(text) is None
    assert FONT_HTTP.search(text) is None
    assert "@import" not in text
    assert "cdn." not in text.lower()
    assert LIVE_STRIPE.search(text) is None
    assert "buy.stripe.com" not in text

    for name in KNOWLEDGE_NAMES:
        assert f"operator/knowledge/{name}" in text
        body = (KNOWLEDGE_DIR / name).read_text(encoding="utf-8")
        marker = body.splitlines()[2] if body.startswith("---") else body.splitlines()[0]
        assert marker.split(":", 1)[-1].strip()[:24] in text or name.removesuffix(".md") in text

    biomes = load_biomes()
    assert len(biomes) == 12
    for doc in biomes:
        assert doc.path.name in text
        assert html.escape(doc.title) in text
        banner = next(
            line for line in doc.text.splitlines() if "NOT MEDICAL ADVICE" in line
        )
        plain = banner.lstrip("> ").lstrip("# ").strip()
        assert "NOT MEDICAL ADVICE" in plain
        assert plain in text


def test_cli_export_offline_prints_summary(tmp_path, capsys):
    out = tmp_path / "guide.html"
    assert main(["export-offline", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert str(out.resolve()) in printed
    assert "bytes:" in printed
    assert "modules: 11" in printed
    assert "biomes: 12" in printed
    assert "sha256:" in printed
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    assert digest in printed


def test_export_refuses_tampered_knowledge(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    target = knowledge / "water.md"
    target.write_text(target.read_text(encoding="utf-8") + "\nTAMPER\n", encoding="utf-8")
    out = tmp_path / "should-not-exist.html"
    with pytest.raises(KnowledgeTamperError, match="modified"):
        export_offline(out, knowledge_dir=knowledge)
    assert not out.exists()


def test_cli_refuses_tampered_manifest(tmp_path, capsys, monkeypatch):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / "shelter.md").write_text("changed\n", encoding="utf-8")

    def fake_export(out_path=None, **_kwargs):
        return export_offline(out_path, knowledge_dir=knowledge)

    monkeypatch.setattr("isurvive.cli.export_offline", fake_export)
    rc = main(["export-offline", "--out", str(tmp_path / "nope.html")])
    assert rc == 1
    err = capsys.readouterr().err
    assert "REFUSED" in err
    assert "hash" in err.lower() or "modified" in err.lower()


def test_landing_page_is_offline_and_complete():
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "NOT MEDICAL ADVICE" in page
    assert "python -m isurvive export-offline" in page
    assert "kit/kit.html" in page
    assert "ISV-PD-PANEL" in page
    assert "$134.99" in page
    assert "Variant A" in page
    assert DISCLOSURE in page
    assert LIVE_STRIPE.search(page) is None
    assert EXT_ASSET.search(page) is None
    assert "https://" not in page
    for name in (
        "BIOME-APPALACHIAN-DRAFT-2026-12-21.md",
        "BIOME-HOT-DESERT-SW-DRAFT-2026-12-21.md",
        "BIOME-PNW-RAINFOREST-DRAFT-2026-12-21.md",
        "BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md",
        "BIOME-GREAT-PLAINS-DRAFT-2026-12-21.md",
        "BIOME-BOREAL-TAIGA-DRAFT-2026-12-21.md",
        "BIOME-ARCTIC-TUNDRA-DRAFT-2026-12-21.md",
        "BIOME-MEDITERRANEAN-CHAPARRAL-DRAFT-2026-12-21.md",
        "BIOME-SUBTROPICAL-WETLAND-GULF-DRAFT-2026-12-21.md",
        "BIOME-COLD-DESERT-GREAT-BASIN-DRAFT-2026-12-21.md",
        "BIOME-TROPICAL-RAINFOREST-DRAFT-2026-12-21.md",
        "BIOME-TROPICAL-SAVANNA-MONSOON-DRAFT-2026-12-21.md",
    ):
        assert name in page
        assert (ROOT / "docs" / "biomes" / name).is_file()


def test_hero_price_guard(tmp_path):
    catalog = tmp_path / "catalog.json"
    catalog.write_text(
        '{"meta":{"price_disclosure":"%s"},"items":[{"sku":"ISV-PD-PANEL","list_price_cents":1}]}'
        % DISCLOSURE,
        encoding="utf-8",
    )
    with pytest.raises(ExportError, match="134.99"):
        export_offline(tmp_path / "x.html", catalog_path=catalog)
