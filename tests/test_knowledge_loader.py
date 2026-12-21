import shutil
from pathlib import Path

import pytest

from isurvive.catalog import ROOT
from isurvive.simulators.knowledge_loader import (
    BANNER,
    KNOWLEDGE_DIR,
    MANIFEST_NAME,
    KnowledgeTamperError,
    generate_manifest,
    load_knowledge,
    main,
    parse_manifest,
    sha256_file,
    verify,
    write_manifest,
)


def _copy_knowledge(tmp_path: Path) -> Path:
    dest = tmp_path / "knowledge"
    shutil.copytree(KNOWLEDGE_DIR, dest)
    return dest


def test_repo_knowledge_manifest_verifies():
    entries = verify()
    assert entries
    loaded = load_knowledge()
    names = {item["name"] for item in loaded}
    assert names == set(entries)
    assert {"water.md", "shelter.md", "navigation.md", "repair.md", "power-compute.md", "kit-assembly.md"} <= names
    for item in loaded:
        assert item["sha256"] == sha256_file(KNOWLEDGE_DIR / item["name"])
        assert item["text"]


def test_generate_matches_committed_manifest():
    generated = generate_manifest()
    committed = (KNOWLEDGE_DIR / MANIFEST_NAME).read_text(encoding="utf-8")
    assert generated == committed
    assert parse_manifest(committed) == verify()


def test_tamper_modified_copy_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    target = knowledge / "water.md"
    target.write_text(target.read_text(encoding="utf-8") + "\nTAMPER\n", encoding="utf-8")
    with pytest.raises(KnowledgeTamperError, match="modified"):
        verify(knowledge)
    with pytest.raises(KnowledgeTamperError, match="modified"):
        load_knowledge(knowledge)


def test_missing_file_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / "shelter.md").unlink()
    with pytest.raises(KnowledgeTamperError, match="missing"):
        load_knowledge(knowledge)


def test_unexpected_markdown_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / "extra.md").write_text("not in the manifest\n", encoding="utf-8")
    with pytest.raises(KnowledgeTamperError, match="unexpected"):
        load_knowledge(knowledge)


def test_unexpected_non_markdown_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / "notes.txt").write_text("stray\n", encoding="utf-8")
    with pytest.raises(KnowledgeTamperError, match="unexpected"):
        verify(knowledge)


def test_symlink_manifest_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    manifest = knowledge / MANIFEST_NAME
    outside = tmp_path / "SHA256SUMS"
    outside.write_text(manifest.read_text(encoding="utf-8"), encoding="utf-8")
    manifest.unlink()
    manifest.symlink_to(outside)
    with pytest.raises(KnowledgeTamperError, match="symlink"):
        verify(knowledge)


def test_missing_manifest_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / MANIFEST_NAME).unlink()
    with pytest.raises(KnowledgeTamperError, match="missing manifest"):
        verify(knowledge)


def test_path_escape_in_manifest_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    digest = "a" * 64
    (knowledge / MANIFEST_NAME).write_text(f"{digest}  ../water.md\n", encoding="utf-8")
    with pytest.raises(KnowledgeTamperError, match="escapes"):
        verify(knowledge)


def test_duplicate_manifest_entry_is_refused():
    digest = "b" * 64
    text = f"{digest}  water.md\n{digest}  water.md\n"
    with pytest.raises(KnowledgeTamperError, match="more than once"):
        parse_manifest(text)


def test_symlink_knowledge_file_is_refused(tmp_path):
    knowledge = _copy_knowledge(tmp_path)
    target = knowledge / "repair.md"
    outside = tmp_path / "outside.md"
    outside.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
    target.unlink()
    target.symlink_to(outside)
    with pytest.raises(KnowledgeTamperError, match="symlink"):
        verify(knowledge)


def test_cli_verify_and_banner(capsys):
    assert "HASH-CHECKED" in BANNER
    assert "signature" in BANNER
    assert main(["verify"]) == 0
    out = capsys.readouterr().out
    assert "HASH-CHECKED" in out
    assert "hash-checked OK" in out


def test_cli_refuses_tamper(tmp_path, capsys):
    knowledge = _copy_knowledge(tmp_path)
    (knowledge / "navigation.md").write_text("changed\n", encoding="utf-8")
    assert main(["verify", "--dir", str(knowledge)]) == 1
    err = capsys.readouterr().err
    assert "REFUSED" in err


def test_write_manifest_roundtrip(tmp_path):
    knowledge = tmp_path / "knowledge"
    knowledge.mkdir()
    (knowledge / "water.md").write_text("plain notes\n", encoding="utf-8")
    write_manifest(knowledge)
    loaded = load_knowledge(knowledge)
    assert loaded[0]["name"] == "water.md"
    assert ROOT.joinpath("operator/knowledge/SHA256SUMS").is_file()
