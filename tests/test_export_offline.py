"""Offline HTML exporter: self-contained guide, banners, and hash checks."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from isurvive.biomes import load_biomes
from isurvive.catalog import ROOT
from isurvive.cli import main
from isurvive.markdown_html import markdown_to_html
from isurvive.offline_export import (
    DISCLOSURE,
    ExportError,
    boil_guidance,
    elevation_to_feet,
    export_offline,
    magnetic_to_true,
    true_to_magnetic,
    wrap_bearing,
)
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
    assert result.flora == 16
    assert result.fauna == 6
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
    assert not Path(str(out) + ".sha256").exists()


def test_export_offline_write_sha256_sidecar(tmp_path):
    out = tmp_path / "isurvive-offline.html"
    result = export_offline(out, write_sha256=True)
    sidecar = Path(str(out) + ".sha256")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    expected = f"{digest}  {out.name}\n"

    assert result.sha256 == digest
    assert sidecar.is_file()
    assert sidecar.read_text(encoding="utf-8") == expected
    assert sidecar.read_bytes() == expected.encode("utf-8")


def test_cli_export_offline_write_sha256(tmp_path, capsys):
    out = tmp_path / "guide.html"
    assert main(["export-offline", "--out", str(out), "--write-sha256"]) == 0
    printed = capsys.readouterr().out
    sidecar = Path(str(out) + ".sha256")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()

    assert digest in printed
    assert sidecar.is_file()
    assert sidecar.read_text(encoding="utf-8") == f"{digest}  {out.name}\n"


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


def _wrap_bearing(degrees: float) -> float:
    return (degrees % 360.0 + 360.0) % 360.0


def test_export_print_styles_and_field_tools(tmp_path):
    out = tmp_path / "isurvive-offline.html"
    result = export_offline(out)
    text = out.read_text(encoding="utf-8")
    compact = re.sub(r"\s+", "", text)

    assert result.modules == 11
    assert result.biomes == 12
    assert result.flora == 16
    assert result.fauna == 6
    assert text.count('data-kind="module"') == 11
    assert text.count('data-kind="biome"') == 12
    assert text.count('data-kind="flora"') == 16
    assert text.count('data-kind="fauna"') == 6

    assert "@media print" in text
    assert "background:#fff" in compact
    assert "break-inside:avoid" in compact
    assert "page-break-inside:avoid" in compact
    assert "page-break-after:always" in compact
    assert "print-cards" in text
    print_css = text.split("@media print", 1)[1].split("</style>", 1)[0]
    assert ".notice" in print_css
    assert ".forage-notice" in print_css
    assert "display:block!important" in print_css.replace(" ", "")
    assert "NOT MEDICAL ADVICE" in text
    assert "Never eat a wild plant on a single identification" in text

    assert 'id="bearing-converter"' in text
    assert 'id="decl-anchor"' in text
    assert 'id="decl-d"' in text
    assert 'id="decl-bearing"' in text
    assert "East is least, West is best" in text
    assert "M = (T − D) mod 360" in text
    assert "T = (M + D) mod 360" in text
    assert "West − example" in text
    assert "East + example" in text
    assert "class='decl-row'" in text
    assert "data-decl=" in text

    west = re.search(r"data-decl='(-[0-9.]+)' data-place='Asheville NC'", text)
    east = re.search(r"data-decl='([0-9.]+)' data-place='Phoenix AZ'", text)
    assert "decl-row.picked" in print_css
    assert "background:#fff!important" in print_css.replace(" ", "")
    assert west and east
    west_d = float(west.group(1))
    east_d = float(east.group(1))
    assert west_d < 0
    assert east_d > 0
    west_mag = _wrap_bearing(100.0 - west_d)
    east_mag = _wrap_bearing(100.0 - east_d)
    assert west_mag > 100.0
    assert east_mag < 100.0
    assert abs(true_to_magnetic(100.0, west_d) - west_mag) < 1e-9
    assert abs(magnetic_to_true(west_mag, west_d) - 100.0) < 1e-9
    assert abs(true_to_magnetic(100.0, east_d) - east_mag) < 1e-9
    assert abs(magnetic_to_true(east_mag, east_d) - 100.0) < 1e-9
    assert abs(true_to_magnetic(2.0, 7.5) - 354.5) < 1e-9
    assert wrap_bearing(-5.5) == 354.5
    west_example = re.search(
        r"West − example: Asheville NC D=([+-]?[0-9.]+)°. True 100° → Magnetic ([0-9.]+)°",
        text,
    )
    east_example = re.search(
        r"East \+ example: Phoenix AZ D=([+-]?[0-9.]+)°. True 100° → Magnetic ([0-9.]+)°",
        text,
    )
    assert west_example and east_example
    assert float(west_example.group(1)) < 0
    assert float(east_example.group(1)) > 0
    assert float(west_example.group(2)) > 100
    assert float(east_example.group(2)) < 100
    assert abs(float(west_example.group(2)) - west_mag) < 0.02
    assert abs(float(east_example.group(2)) - east_mag) < 0.02

    assert 'id="boil-helper"' in text
    assert "D-16" in text
    assert "D-18" in text
    assert "5,000 ft" in text
    assert "6,500 ft" in text
    assert "3 min rolling boil above 5,000 ft" in text
    assert "1 min below" in text
    assert "Boiling does not remove nitrate, salt, or fuel" in text
    assert 'id="boil-ft"' in text
    assert 'id="boil-m"' in text
    assert 'id="boil-elev"' in text
    assert boil_guidance(6000) == {"epa": 3, "cdc_nps": 1, "isurvive": 3}
    assert boil_guidance(5000) == {"epa": 1, "cdc_nps": 1, "isurvive": 1}
    assert boil_guidance(6500) == {"epa": 3, "cdc_nps": 1, "isurvive": 3}
    assert boil_guidance(6500.1) == {"epa": 3, "cdc_nps": 3, "isurvive": 3}
    assert abs(elevation_to_feet(1524, "m") - 5000) < 1.0

    assert EXT_ASSET.search(text) is None
    assert FONT_HTTP.search(text) is None
    assert "@import" not in text
    assert "cdn." not in text.lower()
    assert "fetch(" not in text
    assert "XMLHttpRequest" not in text
    assert LIVE_STRIPE.search(text) is None


def test_bearing_and_boil_math_via_node(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    out = tmp_path / "guide.html"
    export_offline(out)
    script = r"""
const fs = require('fs');
const html = fs.readFileSync(process.argv[1], 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const math = script.split('(function(){')[0];
eval(math);
const west = Number(html.match(/data-decl='(-[0-9.]+)' data-place='Asheville NC'/)[1]);
const east = Number(html.match(/data-decl='([0-9.]+)' data-place='Phoenix AZ'/)[1]);
const payload = {
  westDecl: west,
  eastDecl: east,
  westMag: trueToMagnetic(100, west),
  westTrue: magneticToTrue(trueToMagnetic(100, west), west),
  eastMag: trueToMagnetic(100, east),
  eastTrue: magneticToTrue(trueToMagnetic(100, east), east),
  wrapWest: trueToMagnetic(2, 7.5),
  boil6000ft: boilGuidance(elevationToFeet(6000, 'ft')),
  boil6000m: boilGuidance(elevationToFeet(1829, 'm')),
  boil5000: boilGuidance(5000),
  boil6501: boilGuidance(6501)
};
process.stdout.write(JSON.stringify(payload));
"""
    proc = subprocess.run(
        [node, "-e", script, str(out)],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(proc.stdout)
    assert data["westDecl"] < 0
    assert data["eastDecl"] > 0
    assert data["westMag"] > 100
    assert data["eastMag"] < 100
    assert abs(data["westTrue"] - 100) < 1e-9
    assert abs(data["eastTrue"] - 100) < 1e-9
    assert abs(data["wrapWest"] - 354.5) < 1e-9
    assert data["boil6000ft"] == {"epa": 3, "cdcNps": 1, "isurvive": 3}
    assert data["boil5000"] == {"epa": 1, "cdcNps": 1, "isurvive": 1}
    assert data["boil6501"] == {"epa": 3, "cdcNps": 3, "isurvive": 3}
    assert data["boil6000m"]["epa"] == 3
    assert data["boil6000m"]["isurvive"] == 3
