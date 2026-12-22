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
    WmmError,
    decimal_year_from_date,
    field,
    today_utc,
    verify_against_noaa,
)

KIT_CATALOG = ROOT / "docs" / "kit" / "catalog.json"
FLORA_DIR = ROOT / "docs" / "flora"
FAUNA_DIR = ROOT / "docs" / "fauna"
SOURCES_FLORA_FAUNA = ROOT / "docs" / "SOURCES-FLORA-FAUNA.md"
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
FORAGE_NOTICE = (
    "NOT MEDICAL ADVICE. Never eat a wild plant on a single identification. "
    "Read every deadly-look-alike block before any preparation note. "
    "This guide does not cover mushrooms. Poison hemlock, water hemlock, "
    "death camas, and yew are not food. Check local hunting, fishing, and "
    "trapping laws before you take wildlife."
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
    sources_path: Path | None = None,
    catalog_path: Path | None = None,
    as_of: date | None = None,
) -> ExportResult:
    verify(knowledge_dir)
    modules = load_knowledge(knowledge_dir)
    if len(modules) != 11:
        raise ExportError(f"expected 11 knowledge modules, found {len(modules)}")
    biomes = load_biomes(biome_dir)
    flora = load_field_cards("flora", flora_dir)
    fauna = load_field_cards("fauna", fauna_dir)
    citations = load_flora_fauna_citations(sources_path)
    _assert_card_citations(flora + fauna, citations)
    catalog = _load_catalog(catalog_path)
    wmm_check = verify_against_noaa()
    if not wmm_check.ok:
        raise ExportError(
            "WMM2025 solver failed NOAA test values: " + "; ".join(wmm_check.mismatches[:3])
        )
    day = as_of or today_utc()
    html_text = render_offline_html(
        modules, biomes, catalog, day, flora=flora, fauna=fauna, citations=citations
    )
    target = _resolve_out(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = html_text.encode("utf-8")
    target.write_bytes(data)
    return ExportResult(
        path=target.resolve(),
        bytes=len(data),
        modules=len(modules),
        biomes=len(biomes),
        flora=len(flora),
        fauna=len(fauna),
        sha256=hashlib.sha256(data).hexdigest(),
    )


def render_offline_html(
    modules,
    biomes,
    catalog: dict,
    day: date,
    *,
    flora: list[FieldCard] | None = None,
    fauna: list[FieldCard] | None = None,
    citations: dict[str, str] | None = None,
) -> str:
    module_nav, module_articles = _render_modules(modules)
    biome_options, biome_articles = _render_biomes(biomes)
    flora = flora if flora is not None else load_field_cards("flora")
    fauna = fauna if fauna is not None else load_field_cards("fauna")
    citations = citations if citations is not None else load_flora_fauna_citations()
    field_options, field_articles = _render_field_cards(flora, fauna, citations)
    citation_html = _render_citation_index(citations)
    decl_table = _render_declination(day)
    kit_html = _render_kit(catalog)
    banners = _collect_banners(biomes)
    return _PAGE.format(
        notice=html.escape(TOP_NOTICE),
        forage=html.escape(FORAGE_NOTICE),
        banners=banners,
        module_nav=module_nav,
        module_articles=module_articles,
        biome_options=biome_options,
        biome_articles=biome_articles,
        field_options=field_options,
        field_articles=field_articles,
        citation_html=citation_html,
        decl_table=decl_table,
        kit_html=kit_html,
        as_of=html.escape(day.isoformat()),
        disclosure=html.escape(DISCLOSURE),
        module_count=len(modules),
        biome_count=len(biomes),
        flora_count=len(flora),
        fauna_count=len(fauna),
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


def load_flora_fauna_citations(path: Path | None = None) -> dict[str, str]:
    source = path or SOURCES_FLORA_FAUNA
    if not source.is_file():
        raise ExportError(f"flora/fauna citations missing: {source}")
    text = source.read_text(encoding="utf-8")
    if "CC BY-SA" in text or re.search(r"\bMIT\b", text):
        raise ExportError("flora/fauna citations still carry a stripped license string")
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
        raise ExportError("flora/fauna citations file has no IDs")
    return citations


def _assert_card_citations(cards: list[FieldCard], citations: dict[str, str]) -> None:
    missing: list[str] = []
    for card in cards:
        for source_id in card.sources:
            if source_id not in citations:
                missing.append(f"{card.path.name}:{source_id}")
    if missing:
        raise ExportError("citation IDs missing from docs/SOURCES-FLORA-FAUNA.md: " + ", ".join(missing))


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


def _render_declination(day: date) -> str:
    year = decimal_year_from_date(day)
    rows: list[str] = []
    for biome, place, lat, lon, alt in ANCHORS:
        result = field(lat, lon, alt, year)
        rows.append(
            "<tr>"
            f"<td>{html.escape(biome)}</td>"
            f"<td>{html.escape(place)}</td>"
            f"<td class='n'>{lat:.3f}</td>"
            f"<td class='n'>{lon:.3f}</td>"
            f"<td class='n'>{html.escape(result.declination_ew)}</td>"
            f"<td class='n'>{result.declination_deg:+.2f}</td>"
            f"<td class='n'>{result.inclination_deg:+.2f}</td>"
            "</tr>"
        )
    note = (
        f"Computed at export time with the iSurvive WMM2025 solver for {day.isoformat()} "
        f"(decimal year {year:.4f}). Positive declination is east of true north. "
        "WMM2025 is valid 2025.0–2030.0. Re-check near polar blackout zones. "
        "These figures are a reference table, not a substitute for a local compass check."
    )
    return (
        f"<p>{html.escape(note)}</p>"
        "<div class='tw'><table id='decl'><thead><tr>"
        "<th>Biome / analog</th><th>Anchor</th><th>Lat</th><th>Lon</th>"
        "<th>Declination</th><th>Signed</th><th>Dip</th>"
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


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
    args = parser.parse_args(argv)
    try:
        result = export_offline(args.out)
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
.tabs button,.nav-btn,.hits button{{background:#1b241d;color:var(--fg);border:1px solid var(--bd);border-radius:8px;padding:.55rem .75rem;min-height:44px}}
.tabs button.on,.nav-btn.active{{background:var(--ac);color:#111;border-color:var(--ac);font-weight:700}}
input[type=search],select{{width:100%;max-width:100%;padding:.7rem;border-radius:8px;border:1px solid var(--bd);background:#101612;color:var(--fg);min-height:44px}}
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
.forage-notice{{background:#3a2208;color:#ffe9a8;border-left:4px solid var(--ac);padding:.8rem 1rem;margin:0 0 1rem}}
.banner-list{{padding-left:1.1rem}}
.hits{{margin:.6rem 0 1rem}}
.hits button{{display:block;width:100%;text-align:left;margin:.3rem 0}}
a{{color:var(--ac)}}
img,svg{{max-width:100%}}
@media (max-width:420px){{
  h1{{font-size:1.35rem}}
  table{{min-width:560px}}
  .notice{{font-size:.92rem}}
}}
@media print{{
  :root{{--bg:#fff;--fg:#000;--mut:#333;--ac:#000;--card:#fff;--bd:#999;--warn:#fff}}
  .tabs,.nav,input,select,.hits{{display:none}}
  .panel,article.doc{{display:block!important}}
  .notice{{position:static;border:2px solid #000}}
}}
</style>
</head>
<body>
<div class="notice" role="alert">{notice}</div>
<header>
<p class="lede">Apache-2.0 · airplane-mode field guide · {module_count} knowledge modules · {biome_count} biome supplements · {flora_count} flora pages · {fauna_count} fauna pages</p>
<h1>iSurvive offline guide</h1>
<p>Self-contained copy for a phone or laptop with no network. Search, pick a biome, read flora and fauna cards, check WMM2025 declination anchors, and review the hardware kit / self-source BOM.</p>
<label for="q">Search modules, biomes, flora, and fauna</label>
<input id="q" type="search" placeholder="Search water, cattail, declination, shelter…" autocomplete="off">
<div class="hits" id="hits" hidden></div>
<div class="tabs" role="tablist">
<button type="button" class="on" data-tab="guide">Guide</button>
<button type="button" data-tab="biomes">Biomes</button>
<button type="button" data-tab="field">Flora &amp; Fauna</button>
<button type="button" data-tab="decl">Declination</button>
<button type="button" data-tab="kit">Hardware kit / BOM</button>
<button type="button" data-tab="safety">Safety banners</button>
</div>
</header>
<main>
<section class="panel on" id="tab-guide">
<nav class="nav" id="mod-nav">{module_nav}</nav>
{module_articles}
</section>
<section class="panel" id="tab-biomes">
<label for="biome">Biome supplement</label>
<select id="biome">{biome_options}</select>
{biome_articles}
</section>
<section class="panel" id="tab-field">
<h2>Flora &amp; Fauna</h2>
<blockquote class="forage-notice" role="note">{forage}</blockquote>
<label for="field">Flora card or fauna page</label>
<select id="field">{field_options}</select>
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
<p>{notice}</p>
<blockquote class="forage-notice" role="note">{forage}</blockquote>
{banners}
</section>
</main>
<footer>
<p class="disc">Apache-2.0. Provided "AS IS". {notice} Dollars: {disclosure}.</p>
</footer>
<script>
(function(){{
var tabs=[].slice.call(document.querySelectorAll('.tabs button'));
var panels={{guide:'tab-guide',biomes:'tab-biomes',field:'tab-field',decl:'tab-decl',kit:'tab-kit',safety:'tab-safety'}};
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
  var tab=kind==='biome'?'biomes':(kind==='flora'||kind==='fauna')?'field':'guide';
  showTab(tab);
  var scope=tab==='biomes'?'#tab-biomes article.doc':tab==='field'?'#tab-field article.doc':'#tab-guide article.doc';
  [].forEach.call(document.querySelectorAll(scope),function(a){{
    var on=a.id===id;
    var extra=a.getAttribute('data-kind');
    a.hidden=!on;
    a.className='doc'+(extra&&extra!=='module'?' '+extra:'')+(on?' active':'');
  }});
  if(kind==='biome'){{document.getElementById('biome').value=id;}}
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
}})();
</script>
</body>
</html>
"""
