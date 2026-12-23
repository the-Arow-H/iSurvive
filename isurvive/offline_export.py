"""Build a single-file offline survival guide (stdlib only)."""

from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from isurvive.biomes import SAFETY_MARK, extract_banner, load_biomes
from isurvive.catalog import ROOT
from isurvive.markdown_html import markdown_to_html, split_frontmatter
from isurvive.simulators.knowledge_loader import (
    KnowledgeTamperError,
    load_knowledge,
    verify,
)
from isurvive.wmm import (
    MagneticField,
    WmmError,
    decimal_year_from_date,
    field,
    today_utc,
    verify_against_noaa,
)

KIT_CATALOG = ROOT / "docs" / "kit" / "catalog.json"
FLORA_DIR = ROOT / "docs" / "flora"
FAUNA_DIR = ROOT / "docs" / "fauna"
FIRST_AID_DIR = ROOT / "docs" / "first-aid"
SOURCES_FLORA_FAUNA = ROOT / "docs" / "SOURCES-FLORA-FAUNA.md"
SOURCES_FIRST_AID = ROOT / "docs" / "SOURCES-FIRST-AID.md"
DEFAULT_OUT_NAME = "isurvive-offline.html"
FLORA_FILES = (
    "rules.md",
    "amelanchier-alnifolia.md",
    "asimina-triloba.md",
    "carya-ovata.md",
    "diospyros-virginiana.md",
    "fragaria-virginiana.md",
    "juglans-nigra.md",
    "prunus-serotina.md",
    "prunus-virginiana.md",
    "quercus-alba.md",
    "rubus-idaeus.md",
    "sambucus-nigra-canadensis.md",
    "taraxacum-officinale.md",
    "typha-latifolia.md",
    "urtica-dioica.md",
    "vaccinium-angustifolium.md",
)
FAUNA_FILES = (
    "trapping-legality.md",
    "small-game.md",
    "fish.md",
    "insects.md",
    "field-dressing.md",
    "cooking.md",
)
FIRST_AID_FILES = (
    "read-this-first.md",
    "bleeding.md",
    "hypothermia.md",
    "heat-illness.md",
    "fractures.md",
    "burns.md",
    "bites-stings.md",
    "evacuate.md",
)
FORAGE_NOTICE = (
    "NOT MEDICAL ADVICE. Never eat a wild plant on a single identification. "
    "Read every deadly-look-alike block before any preparation note. "
    "This guide does not cover mushrooms. Poison hemlock, water hemlock, "
    "death camas, and yew are not food. Check local hunting, fishing, and "
    "trapping laws before you take wildlife."
)
FIRST_AID_NOTICE = (
    "NOT MEDICAL ADVICE. These first-aid pages are general education from "
    "public U.S. agency pages. They are not a diagnosis, a prescription, or a "
    "substitute for hands-on training or emergency care. In an emergency call "
    "911 (US/Canada) or your local emergency number."
)
_SOURCE_HEADING = re.compile(r"^##\s+(\S+)\s*$")
_SOURCE_TITLE = re.compile(r"^-\s+Title:\s+(.*\S)\s*$")
_HTTP_URL = re.compile(r"https?://", re.I)
DISCLOSURE = "illustrative retail snapshot (2026-12-21), pending wholesale quotes"
HERO_SKU = "ISV-PD-PANEL"
HERO_PRICE = "$134.99"
KNOWLEDGE_ORDER = (
    "emergency.md",
    "water.md",
    "shelter.md",
    "food.md",
    "navigation.md",
    "weather.md",
    "signaling.md",
    "comms.md",
    "repair.md",
    "power-compute.md",
    "kit-assembly.md",
)
TOP_NOTICE = (
    "NOT MEDICAL ADVICE. General education only. Not a substitute for training "
    "or emergency care. In an emergency call 911 (US/Canada) or your local "
    "emergency number."
)

# Major North America biome hubs plus global analog anchors used by the
# existing tools/wmm check scripts. Coordinates match those helpers.
ANCHORS: tuple[tuple[str, str, float, float, float], ...] = (
    ("Eastern Temperate Forest", "Asheville NC", 35.595, -82.551, 0.65),
    ("Hot Arid Desert", "Phoenix AZ", 33.448, -112.074, 0.331),
    ("Coastal Rainforest", "Seattle WA", 47.606, -122.332, 0.005),
    ("Alpine / High-Mountain", "Denver CO", 39.739, -104.990, 1.609),
    ("Temperate Grasslands", "Oklahoma City OK", 35.468, -97.516, 0.365),
    ("Boreal Forest / Taiga", "Fairbanks AK", 64.838, -147.716, 0.136),
    ("Arctic & Subarctic Tundra", "Utqiagvik AK", 71.290, -156.789, 0.005),
    ("Mediterranean & Chaparral", "San Francisco CA", 37.775, -122.419, 0.016),
    ("Subtropical Wetland", "Miami FL", 25.762, -80.192, 0.002),
    ("Cold Desert / Great Basin", "Reno NV", 39.529, -119.814, 1.37),
    ("Tropical Moist Rainforest", "San Juan PR", 18.466, -66.106, 0.01),
    ("Tropical Savanna & Monsoon", "Hagatna GU", 13.475, 144.751, 0.01),
    ("Tropical rainforest analog", "Manaus BR", -3.119, -60.022, 0.04),
    ("Tropical rainforest analog", "Kinshasa CD", -4.325, 15.322, 0.30),
    ("Mediterranean analog", "Lisbon PT", 38.722, -9.139, 0.003),
    ("Mediterranean analog", "Perth AU", -31.950, 115.860, 0.010),
    ("Savanna analog", "Nairobi KE", -1.286, 36.817, 1.66),
    ("Savanna analog", "Darwin AU", -12.463, 130.845, 0.03),
    ("Cold desert analog", "Ulaanbaatar MN", 47.886, 106.906, 1.35),
    ("Tropical rainforest analog", "Pago Pago AS", -14.278, -170.703, 0.01),
)


class ExportError(ValueError):
    """Raised when the offline guide cannot be exported."""


@dataclass(frozen=True)
class FieldCard:
    kind: str
    slug: str
    title: str
    path: Path
    text: str
    sources: tuple[str, ...]
    plant: bool


@dataclass(frozen=True)
class ExportResult:
    path: Path
    bytes: int
    modules: int
    biomes: int
    flora: int
    fauna: int
    first_aid: int
    sha256: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_offline(
    out_path: Path | str | None = None,
    *,
    knowledge_dir: Path | None = None,
    biome_dir: Path | None = None,
    flora_dir: Path | None = None,
    fauna_dir: Path | None = None,
    first_aid_dir: Path | None = None,
    sources_path: Path | None = None,
    first_aid_sources_path: Path | None = None,
    catalog_path: Path | None = None,
    as_of: date | None = None,
    write_sha256: bool = False,
) -> ExportResult:
    verify(knowledge_dir)
    modules = load_knowledge(knowledge_dir)
    if len(modules) != 11:
        raise ExportError(f"expected 11 knowledge modules, found {len(modules)}")
    biomes = load_biomes(biome_dir)
    flora = load_field_cards("flora", flora_dir)
    fauna = load_field_cards("fauna", fauna_dir)
    first_aid = load_first_aid_pages(first_aid_dir)
    citations = load_flora_fauna_citations(sources_path)
    first_aid_citations = load_first_aid_citations(first_aid_sources_path)
    _assert_card_citations(flora + fauna, citations)
    _assert_card_citations(
        first_aid, first_aid_citations, source_file="docs/SOURCES-FIRST-AID.md"
    )
    catalog = _load_catalog(catalog_path)
    wmm_check = verify_against_noaa()
    if not wmm_check.ok:
        raise ExportError(
            "WMM2025 solver failed NOAA test values: " + "; ".join(wmm_check.mismatches[:3])
        )
    day = as_of or today_utc()
    html_text = render_offline_html(
        modules,
        biomes,
        catalog,
        day,
        flora=flora,
        fauna=fauna,
        first_aid=first_aid,
        citations=citations,
        first_aid_citations=first_aid_citations,
    )
    target = _resolve_out(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = html_text.encode("utf-8")
    target.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    if write_sha256:
        sidecar = Path(str(target) + ".sha256")
        sidecar.write_text(f"{digest}  {target.name}\n", encoding="utf-8")
    return ExportResult(
        path=target.resolve(),
        bytes=len(data),
        modules=len(modules),
        biomes=len(biomes),
        flora=len(flora),
        fauna=len(fauna),
        first_aid=len(first_aid),
        sha256=digest,
    )


def render_offline_html(
    modules,
    biomes,
    catalog: dict,
    day: date,
    *,
    flora: list[FieldCard] | None = None,
    fauna: list[FieldCard] | None = None,
    first_aid: list[FieldCard] | None = None,
    citations: dict[str, str] | None = None,
    first_aid_citations: dict[str, str] | None = None,
) -> str:
    module_nav, module_articles = _render_modules(modules)
    biome_options, biome_articles = _render_biomes(biomes)
    flora = flora if flora is not None else load_field_cards("flora")
    fauna = fauna if fauna is not None else load_field_cards("fauna")
    first_aid = first_aid if first_aid is not None else load_first_aid_pages()
    citations = citations if citations is not None else load_flora_fauna_citations()
    first_aid_citations = (
        first_aid_citations
        if first_aid_citations is not None
        else load_first_aid_citations()
    )
    field_options, field_articles = _render_field_cards(flora, fauna, citations)
    first_aid_options, first_aid_articles = _render_first_aid_pages(
        first_aid, first_aid_citations
    )
    citation_html = _render_citation_index(citations)
    first_aid_citation_html = _render_citation_index(first_aid_citations)
    decl_table = _render_declination(day)
    boil_html = _render_boil_helper()
    kit_html = _render_kit(catalog)
    banners = _collect_banners(biomes)
    return _PAGE.format(
        notice=html.escape(TOP_NOTICE),
        forage=html.escape(FORAGE_NOTICE),
        first_aid_notice=html.escape(FIRST_AID_NOTICE),
        banners=banners,
        module_nav=module_nav,
        module_articles=module_articles,
        biome_options=biome_options,
        biome_articles=biome_articles,
        field_options=field_options,
        field_articles=field_articles,
        citation_html=citation_html,
        first_aid_options=first_aid_options,
        first_aid_articles=first_aid_articles,
        first_aid_citation_html=first_aid_citation_html,
        decl_table=decl_table,
        boil_html=boil_html,
        kit_html=kit_html,
        as_of=html.escape(day.isoformat()),
        disclosure=html.escape(DISCLOSURE),
        module_count=len(modules),
        biome_count=len(biomes),
        flora_count=len(flora),
        fauna_count=len(fauna),
        first_aid_count=len(first_aid),
    )


def _resolve_out(out_path: Path | str | None) -> Path:
    if out_path is None:
        return Path.cwd() / DEFAULT_OUT_NAME
    path = Path(out_path)
    if path.exists() and path.is_dir():
        return path / DEFAULT_OUT_NAME
    if str(out_path).endswith(("/", "\\")):
        return path / DEFAULT_OUT_NAME
    return path


def _frontmatter_sources(text: str) -> tuple[str, ...]:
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
    return tuple(sources)


def load_field_cards(kind: str, directory: Path | None = None) -> list[FieldCard]:
    if kind not in {"flora", "fauna"}:
        raise ExportError(f"unknown field-card kind: {kind}")
    folder = directory or (FLORA_DIR if kind == "flora" else FAUNA_DIR)
    names = FLORA_FILES if kind == "flora" else FAUNA_FILES
    if not folder.is_dir():
        raise ExportError(f"{kind} directory missing: {folder}")
    cards: list[FieldCard] = []
    for name in names:
        path = folder / name
        if not path.is_file():
            raise ExportError(f"{kind} card missing: {path}")
        text = path.read_text(encoding="utf-8")
        if "NOT MEDICAL ADVICE" not in text:
            raise ExportError(f"{path.name} is missing the NOT MEDICAL ADVICE banner")
        if "CC BY-SA" in text or re.search(r"\bMIT\b", text):
            raise ExportError(f"{path.name} still carries a stripped license string")
        meta, _body = split_frontmatter(text)
        title = meta.get("title") or name.removesuffix(".md")
        plant = kind == "flora" and name != "rules.md"
        if plant and "DEADLY LOOK-ALIKES" not in text:
            raise ExportError(f"{path.name} is missing the deadly-look-alike section")
        sources = _frontmatter_sources(text)
        if not sources:
            raise ExportError(f"{path.name} has no citation IDs")
        cards.append(
            FieldCard(
                kind=kind,
                slug=name.removesuffix(".md"),
                title=title,
                path=path,
                text=text,
                sources=sources,
                plant=plant,
            )
        )
    expected = 16 if kind == "flora" else 6
    if len(cards) != expected:
        raise ExportError(f"expected {expected} {kind} pages, found {len(cards)}")
    return cards


def load_first_aid_pages(directory: Path | None = None) -> list[FieldCard]:
    folder = directory or FIRST_AID_DIR
    if not folder.is_dir():
        raise ExportError(f"first-aid directory missing: {folder}")
    cards: list[FieldCard] = []
    for name in FIRST_AID_FILES:
        path = folder / name
        if not path.is_file():
            raise ExportError(f"first-aid page missing: {path}")
        text = path.read_text(encoding="utf-8")
        if "NOT MEDICAL ADVICE" not in text:
            raise ExportError(f"{path.name} is missing the NOT MEDICAL ADVICE banner")
        if "review: clinical-cleared" not in text:
            raise ExportError(f"{path.name} is missing review: clinical-cleared")
        if "reviewed_by: Arow Hieronymus (D-01, 2026-12-23)" not in text:
            raise ExportError(f"{path.name} is missing the D-01 reviewed_by line")
        if "last_reviewed: 2026-12-23" not in text:
            raise ExportError(f"{path.name} is missing last_reviewed: 2026-12-23")
        if (
            "CC BY-SA" in text
            or "pending-clinical" in text
            or "LICENSE-CONTENT" in text
            or re.search(r"\bMIT\b", text)
        ):
            raise ExportError(f"{path.name} still carries a stripped license or draft string")
        meta, _body = split_frontmatter(text)
        title = meta.get("title") or name.removesuffix(".md")
        sources = _frontmatter_sources(text)
        if not sources:
            raise ExportError(f"{path.name} has no citation IDs")
        cards.append(
            FieldCard(
                kind="first-aid",
                slug=name.removesuffix(".md"),
                title=title,
                path=path,
                text=text,
                sources=sources,
                plant=False,
            )
        )
    if len(cards) != 8:
        raise ExportError(f"expected 8 first-aid pages, found {len(cards)}")
    return cards


def _load_citation_file(source: Path, *, missing_label: str, empty_label: str) -> dict[str, str]:
    if not source.is_file():
        raise ExportError(f"{missing_label} missing: {source}")
    text = source.read_text(encoding="utf-8")
    if "CC BY-SA" in text or "LICENSE-CONTENT" in text or re.search(r"\bMIT\b", text):
        raise ExportError(f"{missing_label} still carry a stripped license string")
    citations: dict[str, str] = {}
    current: str | None = None
    for line in text.splitlines():
        heading = _SOURCE_HEADING.match(line)
        if heading:
            current = heading.group(1)
            citations.setdefault(current, current)
            continue
        title = _SOURCE_TITLE.match(line)
        if title and current:
            citations[current] = title.group(1)
    if not citations:
        raise ExportError(empty_label)
    return citations


def load_flora_fauna_citations(path: Path | None = None) -> dict[str, str]:
    return _load_citation_file(
        path or SOURCES_FLORA_FAUNA,
        missing_label="flora/fauna citations",
        empty_label="flora/fauna citations file has no IDs",
    )


def load_first_aid_citations(path: Path | None = None) -> dict[str, str]:
    citations = _load_citation_file(
        path or SOURCES_FIRST_AID,
        missing_label="first-aid citations",
        empty_label="first-aid citations file has no IDs",
    )
    if "project-disclaimer" in citations:
        raise ExportError("first-aid citations still carry a stripped disclaimer entry")
    return citations


def _assert_card_citations(
    cards: list[FieldCard],
    citations: dict[str, str],
    *,
    source_file: str = "docs/SOURCES-FLORA-FAUNA.md",
) -> None:
    missing: list[str] = []
    for card in cards:
        for source_id in card.sources:
            if source_id not in citations:
                missing.append(f"{card.path.name}:{source_id}")
    if missing:
        raise ExportError(f"citation IDs missing from {source_file}: " + ", ".join(missing))


def _load_catalog(catalog_path: Path | None) -> dict:
    path = catalog_path or KIT_CATALOG
    if not path.is_file():
        raise ExportError(f"kit catalog missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _module_sort_key(item: dict[str, str]) -> tuple[int, str]:
    name = item["name"]
    try:
        return (KNOWLEDGE_ORDER.index(name), name)
    except ValueError:
        return (len(KNOWLEDGE_ORDER), name)


def _render_modules(modules: list[dict[str, str]]) -> tuple[str, str]:
    nav: list[str] = []
    articles: list[str] = []
    ordered = sorted(modules, key=_module_sort_key)
    for idx, item in enumerate(ordered):
        meta, _body = split_frontmatter(item["text"])
        title = meta.get("title") or item["name"].removesuffix(".md")
        slug = meta.get("id") or item["name"].removesuffix(".md")
        active = " active" if idx == 0 else ""
        hidden = "" if idx == 0 else " hidden"
        nav.append(
            f'<button type="button" class="nav-btn{active}" data-open="mod-{html.escape(slug, quote=True)}">'
            f"{html.escape(title)}</button>"
        )
        body_html = markdown_to_html(item["text"])
        articles.append(
            f'<article class="doc{active}" id="mod-{html.escape(slug, quote=True)}" '
            f'data-kind="module" data-title="{html.escape(title, quote=True)}"{hidden}>'
            f"<h2>{html.escape(title)}</h2>"
            f'<p class="meta">operator/knowledge/{html.escape(item["name"])} · SHA-256 {html.escape(item["sha256"])}</p>'
            f"{body_html}</article>"
        )
    return "\n".join(nav), "\n".join(articles)


def _render_biomes(biomes) -> tuple[str, str]:
    options: list[str] = []
    articles: list[str] = []
    for idx, doc in enumerate(biomes):
        selected = " selected" if idx == 0 else ""
        hidden = "" if idx == 0 else " hidden"
        active = " active" if idx == 0 else ""
        options.append(
            f'<option value="biome-{html.escape(doc.slug, quote=True)}"{selected}>'
            f"{html.escape(doc.title)}</option>"
        )
        banner = extract_banner(doc.text)
        body_html = markdown_to_html(doc.text)
        articles.append(
            f'<article class="doc biome{active}" id="biome-{html.escape(doc.slug, quote=True)}" '
            f'data-kind="biome" data-title="{html.escape(doc.title, quote=True)}"{hidden}>'
            f"<h2>{html.escape(doc.title)}</h2>"
            f'<p class="meta">docs/biomes/{html.escape(doc.path.name)}</p>'
            f'<pre class="banner-src">{html.escape(banner)}</pre>'
            f"{body_html}</article>"
        )
    return "\n".join(options), "\n".join(articles)


def _render_field_cards(
    flora: list[FieldCard],
    fauna: list[FieldCard],
    citations: dict[str, str],
) -> tuple[str, str]:
    options: list[str] = ['<optgroup label="Flora">']
    articles: list[str] = []
    cards = [*flora, *fauna]
    for idx, card in enumerate(cards):
        if idx == len(flora):
            options.append('</optgroup><optgroup label="Fauna">')
        selected = " selected" if idx == 0 else ""
        hidden = "" if idx == 0 else " hidden"
        active = " active" if idx == 0 else ""
        doc_id = f"{card.kind}-{card.slug}"
        options.append(
            f'<option value="{html.escape(doc_id, quote=True)}"{selected}>'
            f"{html.escape(card.title)}</option>"
        )
        body_html = markdown_to_html(card.text)
        cite_items = "".join(
            f"<li><code>{html.escape(source_id)}</code> — "
            f"{html.escape(citations.get(source_id, source_id))}</li>"
            for source_id in card.sources
        )
        article = (
            f'<article class="doc {html.escape(card.kind)}{active}" id="{html.escape(doc_id, quote=True)}" '
            f'data-kind="{html.escape(card.kind, quote=True)}" '
            f'data-title="{html.escape(card.title, quote=True)}"{hidden}>'
            f"<h2>{html.escape(card.title)}</h2>"
            f'<p class="meta">docs/{html.escape(card.kind)}/{html.escape(card.path.name)}</p>'
            f"{body_html}"
            f"<h3>Citations</h3><ul>{cite_items}</ul>"
            f"</article>"
        )
        if _HTTP_URL.search(article):
            raise ExportError(f"{card.path.name} rendered an external URL into the offline guide")
        articles.append(article)
    options.append("</optgroup>")
    return "\n".join(options), "\n".join(articles)


def _render_first_aid_pages(
    pages: list[FieldCard],
    citations: dict[str, str],
) -> tuple[str, str]:
    options: list[str] = []
    articles: list[str] = []
    for idx, card in enumerate(pages):
        selected = " selected" if idx == 0 else ""
        hidden = "" if idx == 0 else " hidden"
        active = " active" if idx == 0 else ""
        doc_id = f"{card.kind}-{card.slug}"
        options.append(
            f'<option value="{html.escape(doc_id, quote=True)}"{selected}>'
            f"{html.escape(card.title)}</option>"
        )
        body_html = markdown_to_html(card.text)
        cite_items = "".join(
            f"<li><code>{html.escape(source_id)}</code> — "
            f"{html.escape(citations.get(source_id, source_id))}</li>"
            for source_id in card.sources
        )
        article = (
            f'<article class="doc {html.escape(card.kind)}{active}" id="{html.escape(doc_id, quote=True)}" '
            f'data-kind="{html.escape(card.kind, quote=True)}" '
            f'data-title="{html.escape(card.title, quote=True)}"{hidden}>'
            f"<h2>{html.escape(card.title)}</h2>"
            f'<p class="meta">docs/first-aid/{html.escape(card.path.name)}</p>'
            f"{body_html}"
            f"<h3>Citations</h3><ul>{cite_items}</ul>"
            f"</article>"
        )
        if _HTTP_URL.search(article):
            raise ExportError(f"{card.path.name} rendered an external URL into the offline guide")
        articles.append(article)
    return "\n".join(options), "\n".join(articles)


def _render_citation_index(citations: dict[str, str]) -> str:
    items = "".join(
        f"<li><code>{html.escape(source_id)}</code> — {html.escape(title)}</li>"
        for source_id, title in citations.items()
    )
    return (
        "<h3>Citation index</h3>"
        "<p class='meta'>IDs and titles only. This offline file does not open remote pages.</p>"
        f"<ul class='cite-index'>{items}</ul>"
    )


def _collect_banners(biomes) -> str:
    blocks: list[str] = []
    for doc in biomes:
        banner = extract_banner(doc.text)
        if SAFETY_MARK not in banner:
            raise ExportError(f"biome {doc.slug} is missing the {SAFETY_MARK} banner")
        blocks.append(
            f'<li><strong>{html.escape(doc.slug)}</strong>'
            f'<pre class="banner-src">{html.escape(banner)}</pre></li>'
        )
    return "<ul class='banner-list'>" + "".join(blocks) + "</ul>"


def wrap_bearing(degrees: float) -> float:
    """Normalize a bearing onto [0, 360)."""
    return (degrees % 360.0 + 360.0) % 360.0


def true_to_magnetic(true_deg: float, decl_deg: float) -> float:
    """True → Magnetic: M = (T − D) mod 360. East D is +, West D is −."""
    return wrap_bearing(true_deg - decl_deg)


def magnetic_to_true(mag_deg: float, decl_deg: float) -> float:
    """Magnetic → True: T = (M + D) mod 360. East D is +, West D is −."""
    return wrap_bearing(mag_deg + decl_deg)


def elevation_to_feet(value: float, unit: str) -> float:
    if unit == "m":
        return value * 3.280839895
    if unit == "ft":
        return value
    raise ValueError(f"unknown elevation unit: {unit}")


def boil_minutes(feet: float, cutoff_ft: float) -> int:
    """Rolling-boil minutes: 3 above the cutoff, 1 at or below it."""
    return 3 if feet > cutoff_ft else 1


def boil_guidance(feet: float) -> dict[str, int]:
    """D-16 side-by-side boil times for a field elevation in feet."""
    return {
        "epa": boil_minutes(feet, 5000.0),
        "cdc_nps": boil_minutes(feet, 6500.0),
        "isurvive": boil_minutes(feet, 5000.0),
    }


def _declination_rows(day: date) -> list[tuple[str, str, float, float, MagneticField]]:
    year = decimal_year_from_date(day)
    rows: list[tuple[str, str, float, float, MagneticField]] = []
    for biome, place, lat, lon, alt in ANCHORS:
        rows.append((biome, place, lat, lon, field(lat, lon, alt, year)))
    return rows


def _render_declination(day: date) -> str:
    year = decimal_year_from_date(day)
    computed = _declination_rows(day)
    rows: list[str] = []
    options: list[str] = []
    west_example = None
    east_example = None
    for idx, (biome, place, lat, lon, result) in enumerate(computed):
        # Use the same 2-decimal signed value printed in the table so the
        # converter, examples, and hand checks stay consistent.
        signed = float(f"{result.declination_deg:.2f}")
        rows.append(
            "<tr class='decl-row' tabindex='0' "
            f"data-decl='{signed:.2f}' data-place='{html.escape(place, quote=True)}' "
            f"data-idx='{idx}'>"
            f"<td>{html.escape(biome)}</td>"
            f"<td>{html.escape(place)}</td>"
            f"<td class='n'>{lat:.3f}</td>"
            f"<td class='n'>{lon:.3f}</td>"
            f"<td class='n'>{html.escape(result.declination_ew)}</td>"
            f"<td class='n'>{signed:+.2f}</td>"
            f"<td class='n'>{result.inclination_deg:+.2f}</td>"
            "</tr>"
        )
        hemi = "East +" if signed >= 0 else "West −"
        options.append(
            f'<option value="{idx}" data-decl="{signed:.2f}">'
            f"{html.escape(place)} ({signed:+.2f}°, {hemi})</option>"
        )
        if west_example is None and signed < 0:
            west_example = (place, signed)
        if east_example is None and signed > 0:
            east_example = (place, signed)
    note = (
        f"Computed at export time with the iSurvive WMM2025 solver for {day.isoformat()} "
        f"(decimal year {year:.4f}). Positive declination is east of true north. "
        "WMM2025 is valid 2025.0–2030.0. Re-check near polar blackout zones. "
        "These figures are a reference table, not a substitute for a local compass check. "
        "Click a row or pick an anchor to load its signed declination into the bearing converter."
    )
    example_bits: list[str] = []
    if west_example is not None:
        place, signed = west_example
        mag = true_to_magnetic(100.0, signed)
        true_back = magnetic_to_true(mag, signed)
        example_bits.append(
            f"West − example: {html.escape(place)} D={signed:+.2f}°. "
            f"True 100° → Magnetic {mag:.2f}°. Magnetic {mag:.2f}° → True {true_back:.2f}°."
        )
    if east_example is not None:
        place, signed = east_example
        mag = true_to_magnetic(100.0, signed)
        true_back = magnetic_to_true(mag, signed)
        example_bits.append(
            f"East + example: {html.escape(place)} D={signed:+.2f}°. "
            f"True 100° → Magnetic {mag:.2f}°. Magnetic {mag:.2f}° → True {true_back:.2f}°."
        )
    examples = " ".join(example_bits)
    converter = f"""
<section class="card tool" id="bearing-converter">
<h3>Bearing converter</h3>
<p>Declination is signed degrees: East is <b>+</b>, West is <b>−</b>. Memory aid: <b>East is least, West is best</b>. Subtract east declination from a true bearing to get magnetic (the magnetic number is least). West declination makes the magnetic bearing larger (best / bigger).</p>
<p class="formula">True → Magnetic: <code>M = (T − D) mod 360</code></p>
<p class="formula">Magnetic → True: <code>T = (M + D) mod 360</code></p>
<p class="meta" id="bearing-examples">{examples}</p>
<div class="screen-only">
<label for="decl-anchor">Anchor point</label>
<select id="decl-anchor">{''.join(options)}</select>
<label for="decl-d">Declination D (signed degrees)</label>
<input id="decl-d" type="number" step="0.01" inputmode="decimal" value="{float(f'{computed[0][4].declination_deg:.2f}'):.2f}">
<label for="decl-bearing">Bearing (0–360)</label>
<input id="decl-bearing" type="number" min="0" max="360" step="0.1" inputmode="decimal" value="100">
</div>
<p id="bearing-loaded" class="meta">Loaded D from {html.escape(computed[0][1])}: {float(f'{computed[0][4].declination_deg:.2f}'):+.2f}°</p>
<div class="result-grid" id="bearing-out" aria-live="polite">
<p><b>True → Magnetic</b><br><span id="out-mag">—</span></p>
<p><b>Magnetic → True</b><br><span id="out-true">—</span></p>
</div>
<p class="meta">These conversions use the loaded signed D. They are a field aid, not a substitute for a local compass check.</p>
</section>
"""
    return (
        f"<p>{html.escape(note)}</p>"
        "<div class='tw'><table id='decl'><thead><tr>"
        "<th>Biome / analog</th><th>Anchor</th><th>Lat</th><th>Lon</th>"
        "<th>Declination</th><th>Signed</th><th>Dip</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
        + converter
    )


def _render_boil_helper() -> str:
    return """
<section class="card tool print-keep" id="boil-helper">
<h2>Elevation boil-time helper</h2>
<p class="print-keep"><b>NOT MEDICAL ADVICE.</b> Non-clinical water-rule helper only. Decision <b>D-16</b>: show EPA and CDC/NPS side by side, then the iSurvive default.</p>
<p>EPA uses a <b>5,000 ft</b> cutoff. CDC/NPS use a <b>6,500 ft</b> cutoff. Both call for a 1-minute rolling boil at or below their line and 3 minutes above it. iSurvive default: <b>3 min rolling boil above 5,000 ft</b>, <b>1 min below</b>.</p>
<table class="boil-table">
<thead><tr><th>Rule</th><th>Cutoff</th><th>At or below</th><th>Above cutoff</th></tr></thead>
<tbody>
<tr><td>EPA</td><td>5,000 ft (1,524 m)</td><td>1 min rolling boil</td><td>3 min rolling boil</td></tr>
<tr><td>CDC/NPS</td><td>6,500 ft (1,981 m)</td><td>1 min rolling boil</td><td>3 min rolling boil</td></tr>
<tr><td>iSurvive default</td><td>5,000 ft (1,524 m)</td><td>1 min rolling boil</td><td>3 min rolling boil</td></tr>
</tbody>
</table>
<div class="screen-only">
<p>Elevation unit</p>
<div class="unit-toggle" role="group" aria-label="Elevation unit">
<button type="button" class="on" id="boil-ft" data-unit="ft">Feet</button>
<button type="button" id="boil-m" data-unit="m">Meters</button>
</div>
<label for="boil-elev">Elevation</label>
<input id="boil-elev" type="number" min="0" step="1" inputmode="decimal" value="6000">
</div>
<div class="boil-grid" id="boil-out" aria-live="polite">
<p><b>EPA (5,000 ft cutoff)</b><br><span id="boil-epa">3 min rolling boil</span></p>
<p><b>CDC/NPS (6,500 ft cutoff)</b><br><span id="boil-cdc">1 min rolling boil</span></p>
<p><b>iSurvive default</b><br><span id="boil-isv">3 min rolling boil</span></p>
</div>
<p class="meta" id="boil-elev-readout">6000 ft · 1829 m</p>
<blockquote class="forage-notice print-keep" role="note"><b>D-18.</b> Boiling does not remove nitrate, salt, or fuel. Filters and boiling are germ tools. If water may hold chemicals, salt, or fuel, choose a better source. Boiling can concentrate what remains. NOT MEDICAL ADVICE.</blockquote>
</section>
"""


def _cents(value: int | None) -> str:
    if value is None:
        return "TBD"
    sign = "-" if value < 0 else ""
    value = abs(value)
    return f"{sign}${value // 100}.{value % 100:02d}"


def _render_kit(catalog: dict) -> str:
    meta = catalog.get("meta") or {}
    disclosure = meta.get("price_disclosure") or DISCLOSURE
    items = catalog.get("items") or []
    hero = next((item for item in items if item.get("sku") == HERO_SKU), None)
    if hero is None:
        raise ExportError("kit catalog is missing ISV-PD-PANEL")
    list_cents = hero.get("list_price_cents", hero.get("proposed_retail_cents"))
    if list_cents != 13499:
        raise ExportError("Hero ISV-PD-PANEL stamped price is not $134.99")
    rows: list[str] = []
    for item in items:
        price = item.get("list_price_cents", item.get("proposed_retail_cents"))
        rows.append(
            "<tr>"
            f"<td><code>{html.escape(str(item.get('sku', '')))}</code><br>"
            f"<small>{html.escape(str(item.get('name', '')))}</small></td>"
            f"<td>{html.escape(str(item.get('item_type', '')))}</td>"
            f"<td>{html.escape(str(item.get('launch_status', '')))}</td>"
            f"<td class='n'>{_cents(item.get('landed_cost_cents'))}</td>"
            f"<td class='n'>{_cents(item.get('plain_floor_cents'))}</td>"
            f"<td class='n'>{_cents(item.get('fee_inclusive_floor_cents'))}</td>"
            f"<td class='n'><b>{_cents(price)}</b></td>"
            f"<td><small>{html.escape(str(item.get('quote_status', '')))}</small></td>"
            "</tr>"
        )
    vendor = html.escape(str(hero.get("vendor_sku", "")))
    return f"""
<p class="disc">Every dollar figure on this tab is an <b>{html.escape(disclosure)}</b>.</p>
<section class="card hero">
<h3>Hero: <code>{HERO_SKU}</code></h3>
<p class="big">{HERO_PRICE} <small>stamped list price · {html.escape(disclosure)}</small></p>
<ul>
<li>Vendor snapshot: {vendor}</li>
<li>Landed: <b>{_cents(hero.get("landed_cost_cents"))}</b></li>
<li>Plain floor: <b>{_cents(hero.get("plain_floor_cents"))}</b> · fee-inclusive floor: <b>{_cents(hero.get("fee_inclusive_floor_cents"))}</b></li>
<li>Launch status: <code>{html.escape(str(hero.get("launch_status", "")))}</code></li>
<li>Checkout Variant A is ready on the static kit page. This offline file does not open a payment link.</li>
</ul>
</section>
<section class="card">
<h3>Self-source BOM</h3>
<p>Buy the Hero listing later, or self-source the same vendor class. PARK rows stay visible for planning and are not launch scope.</p>
<div class="tw"><table><thead><tr>
<th>SKU</th><th>Type</th><th>Launch</th><th>Landed</th><th>Plain floor</th><th>Fee-incl. floor</th><th>List / parked retail</th><th>Quote status</th>
</tr></thead><tbody>
{''.join(rows)}
</tbody></table></div>
</section>
"""


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        prog="python -m isurvive export-offline",
        description="Write a single-file offline survival guide.",
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_OUT_NAME,
        help=f"output HTML path (default: ./{DEFAULT_OUT_NAME})",
    )
    parser.add_argument(
        "--write-sha256",
        action="store_true",
        help="also write <out>.sha256 in sha256sum -c format",
    )
    args = parser.parse_args(argv)
    try:
        result = export_offline(args.out, write_sha256=args.write_sha256)
    except KnowledgeTamperError as exc:
        print(f"REFUSED: hash-checked knowledge verification failed: {exc}", file=sys.stderr)
        return 1
    except (ExportError, WmmError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {result.path}")
    print(f"bytes: {result.bytes}")
    print(f"modules: {result.modules}")
    print(f"biomes: {result.biomes}")
    print(f"flora: {result.flora}")
    print(f"fauna: {result.fauna}")
    print(f"first-aid: {result.first_aid}")
    print(f"sha256: {result.sha256}")
    return 0


_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,">
<title>iSurvive offline field guide</title>
<style>
:root{{--bg:#0b0f0c;--fg:#e8efe6;--mut:#9fb0a0;--ac:#f2b705;--card:#141b16;--bd:#2c3a2f;--warn:#3a2208}}
*{{box-sizing:border-box}}
html,body{{margin:0;max-width:100%;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
.notice{{position:sticky;top:0;z-index:5;background:var(--ac);color:#111;font-weight:700;padding:.7rem .9rem;text-align:center}}
header,main,footer{{max-width:980px;margin:0 auto;padding:0 1rem}}
header{{padding-top:1rem}}
h1{{margin:.2rem 0 .4rem;font-size:1.6rem}}
.lede,.meta,.disc,small{{color:var(--mut)}}
.meta{{overflow-wrap:anywhere;word-break:break-word}}
.tabs,.nav{{display:flex;flex-wrap:wrap;gap:.4rem;margin:.8rem 0}}
button,select,input{{font:inherit}}
.tabs button,.nav-btn,.hits button,.unit-toggle button{{background:#1b241d;color:var(--fg);border:1px solid var(--bd);border-radius:8px;padding:.55rem .75rem;min-height:44px}}
.tabs button.on,.nav-btn.active,.unit-toggle button.on{{background:var(--ac);color:#111;border-color:var(--ac);font-weight:700}}
input[type=search],input[type=number],select{{width:100%;max-width:100%;padding:.7rem;border-radius:8px;border:1px solid var(--bd);background:#101612;color:var(--fg);min-height:44px}}
.panel{{display:none}}
.panel.on{{display:block}}
.card,article.doc{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:1rem;margin:0 0 1rem;scroll-margin-top:4.5rem;max-width:100%;overflow-wrap:anywhere}}
article.doc[hidden]{{display:none}}
.big{{font-size:1.8rem;font-weight:700;color:var(--ac)}}
.tw{{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}}
table{{border-collapse:collapse;width:100%;min-width:640px}}
td,th,a,code{{overflow-wrap:anywhere;word-break:break-word}}
th,td{{border-bottom:1px solid var(--bd);padding:.45rem;text-align:left;vertical-align:top}}
th{{color:var(--mut);font-size:.78rem;text-transform:uppercase}}
td.n{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
blockquote{{margin:.8rem 0;padding:.6rem .8rem;border-left:4px solid var(--ac);background:var(--warn)}}
pre,code{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#101612;padding:.7rem;border-radius:8px}}
.banner-src{{white-space:pre-wrap;background:#2a2108;color:#ffe9a8;border:1px solid #6a5310}}
.forage-notice,.first-aid-notice{{background:#3a2208;color:#ffe9a8;border-left:4px solid var(--ac);padding:.8rem 1rem;margin:0 0 1rem}}
.banner-list{{padding-left:1.1rem}}
.hits{{margin:.6rem 0 1rem}}
.hits button{{display:block;width:100%;text-align:left;margin:.3rem 0}}
a{{color:var(--ac)}}
img,svg{{max-width:100%}}
.tool label{{display:block;margin:.55rem 0 .2rem}}
.formula{{font-variant-numeric:tabular-nums}}
.decl-row{{cursor:pointer}}
.decl-row:hover,.decl-row.picked{{background:#1b241d}}
.unit-toggle{{display:flex;flex-wrap:wrap;gap:.4rem;margin:.4rem 0 .6rem}}
.unit-toggle button.on{{background:var(--ac);color:#111;border-color:var(--ac);font-weight:700}}
.result-grid,.boil-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:.6rem;margin:.8rem 0}}
.result-grid p,.boil-grid p{{margin:0;padding:.7rem;border:1px solid var(--bd);border-radius:8px;background:#101612}}
.boil-table{{min-width:0}}
.boil-table td:first-child,.boil-table th:first-child{{white-space:nowrap}}
.print-options{{margin:.6rem 0 0}}
.print-options label{{display:flex;align-items:center;gap:.5rem;min-height:44px}}
@media (max-width:420px){{
  h1{{font-size:1.35rem}}
  table{{min-width:560px}}
  .boil-table{{min-width:0}}
  .notice{{font-size:.92rem}}
  .result-grid,.boil-grid{{grid-template-columns:1fr}}
}}
@media print{{
  :root{{--bg:#fff;--fg:#000;--mut:#222;--ac:#000;--card:#fff;--bd:#000;--warn:#fff}}
  html,body{{background:#fff!important;color:#000!important;font:12pt/1.45 Georgia,"Times New Roman",serif}}
  h1,h2,h3,th,.notice,.forage-notice,.first-aid-notice{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
  h1{{font-size:16pt}}
  h2{{font-size:14pt}}
  h3{{font-size:12pt}}
  header,main,footer{{max-width:none;padding:0}}
  .tabs,.nav,.hits,.screen-only,.print-options,button,input,select,label[for=q],label[for=biome],label[for=field],label[for=firstaid]{{display:none!important}}
  .panel,article.doc,article.doc[hidden]{{display:block!important}}
  .notice,.forage-notice,.first-aid-notice{{
    display:block!important;position:static!important;background:#fff!important;color:#000!important;
    border:2px solid #000;font-weight:700;padding:.5rem .6rem
  }}
  .print-keep{{display:block!important;background:#fff!important;color:#000!important}}
  .card,article.doc,.tool,table,blockquote,pre,.banner-src,.result-grid p,.boil-grid p,
  .decl-row,.decl-row:hover,.decl-row.picked,tr,td,th{{
    background:#fff!important;color:#000!important;box-shadow:none
  }}
  .card,article.doc,.tool,table,blockquote,pre,.banner-src,.result-grid p,.boil-grid p{{
    border:1px solid #000;break-inside:avoid;page-break-inside:avoid
  }}
  article.doc,article.biome,article.flora,article.fauna,article.first-aid{{
    break-inside:avoid;page-break-inside:avoid;margin:0 0 12pt
  }}
  body.print-cards article.doc,body.print-cards .card{{
    break-after:page;page-break-after:always
  }}
  a{{color:#000;text-decoration:none}}
  table{{min-width:0;width:100%}}
  .tw{{overflow:visible}}
}}
</style>
</head>
<body>
<div class="notice" role="alert">{notice}</div>
<header>
<p class="lede">Apache-2.0 · airplane-mode field guide · {module_count} knowledge modules · {biome_count} biome supplements · {flora_count} flora pages · {fauna_count} fauna pages · {first_aid_count} first-aid pages</p>
<h1>iSurvive offline guide</h1>
<p>Self-contained copy for a phone or laptop with no network. Search, pick a biome, read first-aid pages and flora and fauna cards, convert bearings with WMM2025 declination, check boil time by elevation, and review the hardware kit / self-source BOM.</p>
<div class="screen-only">
<label for="q">Search modules, biomes, first aid, flora, and fauna</label>
<input id="q" type="search" placeholder="Search water, cattail, bleeding, declination, shelter…" autocomplete="off">
<div class="hits" id="hits" hidden></div>
<div class="tabs" role="tablist">
<button type="button" class="on" data-tab="guide">Guide</button>
<button type="button" data-tab="biomes">Biomes</button>
<button type="button" data-tab="firstaid">First aid</button>
<button type="button" data-tab="field">Flora &amp; Fauna</button>
<button type="button" data-tab="decl">Declination</button>
<button type="button" data-tab="kit">Hardware kit / BOM</button>
<button type="button" data-tab="safety">Safety banners</button>
</div>
<p class="print-options"><label><input id="print-cards" type="checkbox"> Print one card per page (binder / laminate)</label></p>
</div>
</header>
<main>
<section class="panel on" id="tab-guide">
{boil_html}
<nav class="nav" id="mod-nav">{module_nav}</nav>
{module_articles}
</section>
<section class="panel" id="tab-biomes">
<div class="screen-only">
<label for="biome">Biome supplement</label>
<select id="biome">{biome_options}</select>
</div>
{biome_articles}
</section>
<section class="panel" id="tab-firstaid">
<h2>First aid</h2>
<blockquote class="first-aid-notice print-keep" role="note">{first_aid_notice}</blockquote>
<div class="screen-only">
<label for="firstaid">First-aid page</label>
<select id="firstaid">{first_aid_options}</select>
</div>
{first_aid_articles}
{first_aid_citation_html}
</section>
<section class="panel" id="tab-field">
<h2>Flora &amp; Fauna</h2>
<blockquote class="forage-notice print-keep" role="note">{forage}</blockquote>
<div class="screen-only">
<label for="field">Flora card or fauna page</label>
<select id="field">{field_options}</select>
</div>
{field_articles}
{citation_html}
</section>
<section class="panel" id="tab-decl">
<h2>WMM2025 declination reference</h2>
<p class="meta">Export date {as_of}</p>
{decl_table}
</section>
<section class="panel" id="tab-kit">
<h2>Hardware kit / self-source BOM</h2>
{kit_html}
</section>
<section class="panel" id="tab-safety">
<h2>NOT MEDICAL ADVICE banners</h2>
<p class="print-keep">{notice}</p>
<blockquote class="first-aid-notice print-keep" role="note">{first_aid_notice}</blockquote>
<blockquote class="forage-notice print-keep" role="note">{forage}</blockquote>
{banners}
</section>
</main>
<footer>
<p class="disc">Apache-2.0. Provided "AS IS". {notice} Dollars: {disclosure}.</p>
</footer>
<script>
function wrapBearing(deg){{
  var n=Number(deg);
  if(!isFinite(n))return NaN;
  return ((n%360)+360)%360;
}}
function trueToMagnetic(trueDeg,declDeg){{
  return wrapBearing(Number(trueDeg)-Number(declDeg));
}}
function magneticToTrue(magDeg,declDeg){{
  return wrapBearing(Number(magDeg)+Number(declDeg));
}}
function elevationToFeet(value,unit){{
  var n=Number(value);
  if(!isFinite(n)||n<0)return NaN;
  return unit==='m'?n*3.280839895:n;
}}
function boilMinutes(feet,cutoff){{
  return feet>cutoff?3:1;
}}
function boilGuidance(feet){{
  return {{epa:boilMinutes(feet,5000),cdcNps:boilMinutes(feet,6500),isurvive:boilMinutes(feet,5000)}};
}}
(function(){{
var tabs=[].slice.call(document.querySelectorAll('.tabs button'));
var panels={{guide:'tab-guide',biomes:'tab-biomes',firstaid:'tab-firstaid',field:'tab-field',decl:'tab-decl',kit:'tab-kit',safety:'tab-safety'}};
function showTab(name){{
  tabs.forEach(function(b){{b.className=b.getAttribute('data-tab')===name?'on':'';}});
  Object.keys(panels).forEach(function(k){{
    document.getElementById(panels[k]).className='panel'+(k===name?' on':'');
  }});
}}
tabs.forEach(function(b){{b.addEventListener('click',function(){{showTab(b.getAttribute('data-tab'));}});}});
function openDoc(id){{
  var el=document.getElementById(id);
  if(!el)return;
  var kind=el.getAttribute('data-kind');
  var tab=kind==='biome'?'biomes':kind==='first-aid'?'firstaid':(kind==='flora'||kind==='fauna')?'field':'guide';
  showTab(tab);
  var scope=tab==='biomes'?'#tab-biomes article.doc':tab==='firstaid'?'#tab-firstaid article.doc':tab==='field'?'#tab-field article.doc':'#tab-guide article.doc';
  [].forEach.call(document.querySelectorAll(scope),function(a){{
    var on=a.id===id;
    var extra=a.getAttribute('data-kind');
    a.hidden=!on;
    a.className='doc'+(extra&&extra!=='module'?' '+extra:'')+(on?' active':'');
  }});
  if(kind==='biome'){{document.getElementById('biome').value=id;}}
  if(kind==='first-aid'){{document.getElementById('firstaid').value=id;}}
  if(kind==='flora'||kind==='fauna'){{document.getElementById('field').value=id;}}
  [].forEach.call(document.querySelectorAll('#mod-nav .nav-btn'),function(btn){{
    btn.className='nav-btn'+(btn.getAttribute('data-open')===id?' active':'');
  }});
  el.scrollIntoView({{block:'start'}});
  window.scrollBy(0,-72);
}}
[].forEach.call(document.querySelectorAll('#mod-nav .nav-btn'),function(btn){{
  btn.addEventListener('click',function(){{openDoc(btn.getAttribute('data-open'));}});
}});
document.getElementById('biome').addEventListener('change',function(){{openDoc(this.value);}});
document.getElementById('firstaid').addEventListener('change',function(){{openDoc(this.value);}});
document.getElementById('field').addEventListener('change',function(){{openDoc(this.value);}});
var hits=document.getElementById('hits');
document.getElementById('q').addEventListener('input',function(){{
  var q=this.value.trim().toLowerCase();
  hits.innerHTML='';
  if(!q){{hits.hidden=true;return;}}
  var found=0;
  [].forEach.call(document.querySelectorAll('article.doc'),function(article){{
    var text=(article.getAttribute('data-title')+' '+article.textContent).toLowerCase();
    var at=text.indexOf(q);
    if(at<0)return;
    found+=1;
    var btn=document.createElement('button');
    btn.type='button';
    var snippet=article.textContent.replace(/\\s+/g,' ').trim();
    var pos=snippet.toLowerCase().indexOf(q);
    var start=Math.max(0,pos-40);
    btn.textContent=article.getAttribute('data-title')+' — '+snippet.slice(start,start+140);
    btn.addEventListener('click',function(){{openDoc(article.id);}});
    hits.appendChild(btn);
  }});
  hits.hidden=false;
  if(!found){{hits.textContent='No matches.';}}
}});
var printCards=document.getElementById('print-cards');
if(printCards){{
  printCards.addEventListener('change',function(){{
    document.body.className=this.checked?'print-cards':'';
  }});
}}
function formatBearing(value){{
  return isFinite(value)?value.toFixed(2)+'°':'—';
}}
function loadDeclination(signed,place,idx){{
  var d=document.getElementById('decl-d');
  var sel=document.getElementById('decl-anchor');
  if(d)d.value=Number(signed).toFixed(2);
  if(sel&&idx!=null)sel.value=String(idx);
  var loaded=document.getElementById('bearing-loaded');
  if(loaded){{
    var n=Number(signed);
    var hemi=n>=0?'East +':'West −';
    loaded.textContent='Loaded D from '+(place||'manual entry')+': '+(n>=0?'+':'')+n.toFixed(2)+'° ('+hemi+')';
  }}
  [].forEach.call(document.querySelectorAll('#decl .decl-row'),function(row){{
    row.className='decl-row'+(String(row.getAttribute('data-idx'))===String(idx)?' picked':'');
  }});
  updateBearing();
}}
function updateBearing(){{
  var dEl=document.getElementById('decl-d');
  var bEl=document.getElementById('decl-bearing');
  var magEl=document.getElementById('out-mag');
  var trueEl=document.getElementById('out-true');
  if(!dEl||!bEl||!magEl||!trueEl)return;
  var d=Number(dEl.value);
  var b=Number(bEl.value);
  if(!isFinite(d)||!isFinite(b)||b<0||b>360){{
    magEl.textContent='Enter a bearing from 0 to 360.';
    trueEl.textContent='Enter a bearing from 0 to 360.';
    return;
  }}
  var mag=trueToMagnetic(b,d);
  var tru=magneticToTrue(b,d);
  magEl.textContent='If '+b.toFixed(1)+'° is true, magnetic is '+formatBearing(mag)+'  [M = (T − D) mod 360]';
  trueEl.textContent='If '+b.toFixed(1)+'° is magnetic, true is '+formatBearing(tru)+'  [T = (M + D) mod 360]';
}}
var declTable=document.getElementById('decl');
if(declTable){{
  declTable.addEventListener('click',function(ev){{
    var row=ev.target.closest?ev.target.closest('.decl-row'):null;
    if(!row)return;
    loadDeclination(row.getAttribute('data-decl'),row.getAttribute('data-place'),row.getAttribute('data-idx'));
  }});
  declTable.addEventListener('keydown',function(ev){{
    if(ev.key!=='Enter'&&ev.key!==' ')return;
    var row=ev.target.closest?ev.target.closest('.decl-row'):null;
    if(!row)return;
    ev.preventDefault();
    loadDeclination(row.getAttribute('data-decl'),row.getAttribute('data-place'),row.getAttribute('data-idx'));
  }});
}}
var declAnchor=document.getElementById('decl-anchor');
if(declAnchor){{
  declAnchor.addEventListener('change',function(){{
    var opt=this.options[this.selectedIndex];
    var row=document.querySelector('#decl .decl-row[data-idx="'+this.value+'"]');
    loadDeclination(opt.getAttribute('data-decl'),row?row.getAttribute('data-place'):opt.textContent,this.value);
  }});
}}
var declD=document.getElementById('decl-d');
var declB=document.getElementById('decl-bearing');
if(declD)declD.addEventListener('input',function(){{
  var loaded=document.getElementById('bearing-loaded');
  var n=Number(this.value);
  if(loaded&&isFinite(n)){{
    var hemi=n>=0?'East +':'West −';
    loaded.textContent='Loaded D from manual entry: '+(n>=0?'+':'')+n.toFixed(2)+'° ('+hemi+')';
  }}
  [].forEach.call(document.querySelectorAll('#decl .decl-row'),function(row){{
    row.className='decl-row';
  }});
  updateBearing();
}});
if(declB)declB.addEventListener('input',updateBearing);
updateBearing();
var boilUnit='ft';
function updateBoil(){{
  var input=document.getElementById('boil-elev');
  var epa=document.getElementById('boil-epa');
  var cdc=document.getElementById('boil-cdc');
  var isv=document.getElementById('boil-isv');
  var readout=document.getElementById('boil-elev-readout');
  if(!input||!epa||!cdc||!isv)return;
  var feet=elevationToFeet(input.value,boilUnit);
  if(!isFinite(feet)){{
    epa.textContent='Enter a non-negative elevation.';
    cdc.textContent='Enter a non-negative elevation.';
    isv.textContent='Enter a non-negative elevation.';
    if(readout)readout.textContent='';
    return;
  }}
  var g=boilGuidance(feet);
  epa.textContent=g.epa+' min rolling boil';
  cdc.textContent=g.cdcNps+' min rolling boil';
  isv.textContent=g.isurvive+' min rolling boil (3 min above 5,000 ft, 1 min below)';
  var meters=feet/3.280839895;
  if(readout)readout.textContent=feet.toFixed(0)+' ft · '+meters.toFixed(0)+' m';
}}
function setBoilUnit(unit){{
  var input=document.getElementById('boil-elev');
  if(input&&isFinite(Number(input.value))){{
    var feet=elevationToFeet(input.value,boilUnit);
    if(isFinite(feet))input.value=unit==='m'?(feet/3.280839895).toFixed(1):feet.toFixed(1);
  }}
  boilUnit=unit;
  var ftBtn=document.getElementById('boil-ft');
  var mBtn=document.getElementById('boil-m');
  if(ftBtn)ftBtn.className=unit==='ft'?'on':'';
  if(mBtn)mBtn.className=unit==='m'?'on':'';
  updateBoil();
}}
var boilFt=document.getElementById('boil-ft');
var boilM=document.getElementById('boil-m');
var boilElev=document.getElementById('boil-elev');
if(boilFt)boilFt.addEventListener('click',function(){{setBoilUnit('ft');}});
if(boilM)boilM.addEventListener('click',function(){{setBoilUnit('m');}});
if(boilElev)boilElev.addEventListener('input',updateBoil);
updateBoil();
window.iSurviveOffline={{
  wrapBearing:wrapBearing,
  trueToMagnetic:trueToMagnetic,
  magneticToTrue:magneticToTrue,
  elevationToFeet:elevationToFeet,
  boilGuidance:boilGuidance
}};
}})();
</script>
</body>
</html>
"""
