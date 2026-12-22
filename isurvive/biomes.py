"""Offline reader for the 12 biome field supplements in docs/biomes/."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from isurvive.catalog import ROOT

BIOME_DIR = ROOT / "docs" / "biomes"
SAFETY_MARK = "NOT MEDICAL ADVICE"
FALLBACK_BANNER = (
    "> ## NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY\n"
    "> This supplement covers terrain, weather, water-source mechanics, shelter and "
    "gear mechanics, fire logistics, navigation, and radio. It contains no first-aid, "
    "medical, clinical, or treatment guidance. For any injury or illness, call 911 or "
    "your local emergency number and follow a qualified professional."
)

_DRAFT_NAME = re.compile(r"^BIOME-(.+)-DRAFT-\d{4}-\d{2}-\d{2}\.md$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_README_ORDER = (
    "appalachian",
    "hot-desert-sw",
    "pnw-rainforest",
    "alpine-rockies-sierra",
    "great-plains",
    "boreal-taiga",
    "arctic-tundra",
    "mediterranean-chaparral",
    "subtropical-wetland-gulf",
    "cold-desert-great-basin",
    "tropical-rainforest",
    "tropical-savanna-monsoon",
)


class BiomeError(ValueError):
    """Raised when a biome supplement cannot be listed, searched, or shown."""


@dataclass(frozen=True)
class BiomeDoc:
    slug: str
    title: str
    path: Path
    word_count: int
    text: str


@dataclass(frozen=True)
class SearchHit:
    slug: str
    heading: str
    snippet: str
    line_no: int


def slug_from_filename(name: str) -> str:
    match = _DRAFT_NAME.match(name)
    if not match:
        raise BiomeError(f"not a biome supplement filename: {name}")
    return match.group(1).lower()


def _title_from_text(text: str, fallback: str) -> str:
    for line in text.splitlines():
        heading = _HEADING.match(line)
        if heading and len(heading.group(1)) == 1:
            return heading.group(2).strip()
    return fallback


def _word_count(text: str) -> int:
    return len(text.split())


def load_biomes(directory: Path | None = None) -> list[BiomeDoc]:
    biome_dir = directory or BIOME_DIR
    if not biome_dir.is_dir():
        raise BiomeError(f"biome directory missing: {biome_dir}")
    docs: list[BiomeDoc] = []
    for path in sorted(biome_dir.glob("BIOME-*-DRAFT-*.md")):
        slug = slug_from_filename(path.name)
        text = path.read_text(encoding="utf-8")
        docs.append(
            BiomeDoc(
                slug=slug,
                title=_title_from_text(text, slug),
                path=path,
                word_count=_word_count(text),
                text=text,
            )
        )
    if len(docs) != 12:
        raise BiomeError(f"expected 12 biome supplements in {biome_dir}, found {len(docs)}")
    order = {slug: i for i, slug in enumerate(_README_ORDER)}
    docs.sort(key=lambda doc: (order.get(doc.slug, 99), doc.slug))
    return docs


def resolve_biome(slug: str, docs: list[BiomeDoc] | None = None) -> BiomeDoc:
    catalog = docs if docs is not None else load_biomes()
    raw = slug.strip()
    needle = raw.lower()
    if needle.endswith(".md"):
        try:
            needle = slug_from_filename(Path(raw).name)
        except BiomeError:
            needle = Path(raw).name.lower().removesuffix(".md")
    aliases = {doc.slug: doc for doc in catalog}
    for doc in catalog:
        aliases[doc.path.name.lower()] = doc
        aliases[doc.path.stem.lower()] = doc
    if needle in aliases:
        return aliases[needle]
    prefix_hits = [doc for doc in catalog if doc.slug.startswith(needle)]
    if len(prefix_hits) == 1:
        return prefix_hits[0]
    known = ", ".join(doc.slug for doc in catalog)
    raise BiomeError(f"unknown biome slug {slug!r}. Known slugs: {known}")


def extract_banner(text: str) -> str:
    lines = text.splitlines()
    start = 0
    while start < min(20, len(lines)) and not lines[start].startswith(">"):
        start += 1
    end = start
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    banner = "\n".join(lines[start:end]).strip()
    if SAFETY_MARK in banner:
        return banner
    return FALLBACK_BANNER


def _headings(lines: list[str]) -> list[tuple[int, int, str]]:
    found: list[tuple[int, int, str]] = []
    for i, line in enumerate(lines):
        match = _HEADING.match(line)
        if match:
            found.append((i, len(match.group(1)), match.group(2).strip()))
    return found


def extract_section(text: str, heading_substring: str) -> str:
    needle = heading_substring.strip().lower()
    if not needle:
        raise BiomeError("section heading substring is empty")
    lines = text.splitlines()
    headings = _headings(lines)
    match_idx = None
    match_level = 0
    match_line = 0
    for i, (line_no, level, title) in enumerate(headings):
        if needle in title.lower():
            match_idx = i
            match_level = level
            match_line = line_no
            break
    if match_idx is None:
        raise BiomeError(f"no section heading matching {heading_substring!r}")
    end = len(lines)
    for line_no, level, _title in headings[match_idx + 1 :]:
        if level <= match_level:
            end = line_no
            break
    body = "\n".join(lines[match_line:end]).rstrip() + "\n"
    banner = extract_banner(text)
    if SAFETY_MARK in body:
        return body
    return banner + "\n\n" + body


def render_show(doc: BiomeDoc, section: str | None = None) -> str:
    if section:
        rendered = extract_section(doc.text, section)
    else:
        rendered = doc.text if doc.text.endswith("\n") else doc.text + "\n"
    if SAFETY_MARK not in rendered:
        rendered = extract_banner(doc.text) + "\n\n" + rendered
    return rendered


def _current_heading(headings: list[tuple[int, int, str]], line_no: int) -> str:
    current = "(lead)"
    for idx, _level, title in headings:
        if idx > line_no:
            break
        current = title
    return current


def _snippet(line: str, width: int = 140) -> str:
    text = re.sub(r"\s+", " ", line).strip()
    if len(text) <= width:
        return text
    return text[: width - 1].rstrip() + "…"


def search_biomes(query: str, limit: int = 20, docs: list[BiomeDoc] | None = None) -> list[SearchHit]:
    needle = query.strip().lower()
    if not needle:
        raise BiomeError("search query is empty")
    if limit < 1:
        raise BiomeError("--limit must be >= 1")
    catalog = docs if docs is not None else load_biomes()
    hits: list[SearchHit] = []
    for doc in catalog:
        lines = doc.text.splitlines()
        headings = _headings(lines)
        for i, line in enumerate(lines):
            if needle not in line.lower():
                continue
            hits.append(
                SearchHit(
                    slug=doc.slug,
                    heading=_current_heading(headings, i),
                    snippet=_snippet(line),
                    line_no=i + 1,
                )
            )
            if len(hits) >= limit:
                return hits
    return hits


def format_list(docs: list[BiomeDoc] | None = None) -> str:
    catalog = docs if docs is not None else load_biomes()
    rows = [f"{'slug':<28} {'words':>6}  title"]
    for doc in catalog:
        rows.append(f"{doc.slug:<28} {doc.word_count:>6}  {doc.title}")
    rows.append(f"{len(catalog)} biome supplement(s)")
    return "\n".join(rows)


def format_search(hits: list[SearchHit], query: str) -> str:
    if not hits:
        return f"0 matches for {query!r}"
    lines = [f"{len(hits)} match(es) for {query!r}"]
    for hit in hits:
        lines.append(f"{hit.slug}  {hit.heading}")
        lines.append(f"  L{hit.line_no}: {hit.snippet}")
    return "\n".join(lines)
