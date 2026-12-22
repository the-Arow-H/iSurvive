"""CLI and library tests for offline biome list/search/show."""

from isurvive.biomes import (
    SAFETY_MARK,
    extract_section,
    load_biomes,
    render_show,
    resolve_biome,
    search_biomes,
    slug_from_filename,
)
from isurvive.cli import main


def test_slug_from_filename():
    assert slug_from_filename("BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md") == (
        "alpine-rockies-sierra"
    )


def test_load_biomes_lists_twelve_with_titles_and_words():
    docs = load_biomes()
    assert len(docs) == 12
    slugs = [doc.slug for doc in docs]
    assert slugs[0] == "appalachian"
    assert "alpine-rockies-sierra" in slugs
    assert len(set(slugs)) == 12
    for doc in docs:
        assert doc.title
        assert doc.word_count > 1000
        assert SAFETY_MARK in doc.text
        assert doc.path.is_file()


def test_cli_biomes_list(capsys):
    assert main(["biomes", "list"]) == 0
    out = capsys.readouterr().out
    assert "12 biome supplement(s)" in out
    assert "alpine-rockies-sierra" in out
    assert "Alpine & High-Mountain Regional Field Supplement" in out
    assert "tropical-savanna-monsoon" in out


def test_search_is_case_insensitive_and_reports_heading_and_snippet():
    hits = search_biomes("WMM2025", limit=5)
    assert hits
    assert all(hit.slug for hit in hits)
    assert all(hit.heading for hit in hits)
    assert all(hit.snippet for hit in hits)
    lowered = search_biomes("wmm2025", limit=5)
    assert [hit.line_no for hit in hits] == [hit.line_no for hit in lowered]


def test_cli_biomes_search_limit(capsys):
    assert main(["biomes", "search", "declination", "--limit", "3"]) == 0
    out = capsys.readouterr().out
    assert "3 match(es)" in out
    assert out.count("  L") == 3


def test_cli_biomes_search_no_matches(capsys):
    assert main(["biomes", "search", "zzzxxyyzz-no-such-term"]) == 1
    out = capsys.readouterr().out
    assert "0 matches" in out


def test_resolve_aliases_and_unknown_slug():
    doc = resolve_biome("alpine-rockies-sierra")
    assert resolve_biome("ALPINE").slug == doc.slug
    assert resolve_biome(doc.path.name).slug == doc.slug
    try:
        resolve_biome("not-a-biome")
    except Exception as exc:
        assert "unknown biome slug" in str(exc)
    else:
        raise AssertionError("expected unknown slug to fail")


def test_show_full_document_keeps_banner(capsys):
    assert main(["biomes", "show", "hot-desert-sw"]) == 0
    out = capsys.readouterr().out
    assert SAFETY_MARK in out
    assert "Hot Arid Desert" in out
    source = resolve_biome("hot-desert-sw").text
    assert source.strip() in out


def test_show_section_keeps_banner_and_stops_at_next_heading():
    doc = resolve_biome("alpine-rockies-sierra")
    section = extract_section(doc.text, "navigation")
    assert SAFETY_MARK in section
    assert "Alpine topo navigation" in section
    assert "## 6. Regional offline comms" not in section
    rendered = render_show(doc, section="Water sourcing")
    assert SAFETY_MARK in rendered
    assert "Boil rules" in rendered
    assert "## 3. Alpine shelter" not in rendered


def test_cli_show_section(capsys):
    assert main(["biomes", "show", "pnw-rainforest", "--section", "navigation"]) == 0
    out = capsys.readouterr().out
    assert SAFETY_MARK in out
    assert "navigation" in out.lower()


def test_cli_show_unknown_section(capsys):
    assert main(["biomes", "show", "great-plains", "--section", "no-such-heading-xyz"]) == 2
    err = capsys.readouterr().err
    assert "no section heading matching" in err
