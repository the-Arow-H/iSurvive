"""Hash-checked loader for operator/knowledge/*.md.

Generates and verifies a SHA-256 manifest. Refuses to load any modified,
missing, or unexpected file. This is hash-checked, not a digital signature.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import sys
from pathlib import Path

from isurvive.catalog import ROOT

KNOWLEDGE_DIR = ROOT / "operator" / "knowledge"
MANIFEST_NAME = "SHA256SUMS"
BANNER = "HASH-CHECKED — operator/knowledge SHA-256 manifest (not a digital signature)"


class KnowledgeTamperError(ValueError):
    """Raised when the knowledge tree does not match the hash-checked manifest."""


def default_manifest_path(directory: Path | None = None) -> Path:
    return (directory or KNOWLEDGE_DIR) / MANIFEST_NAME


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate_manifest(directory: Path | None = None) -> str:
    knowledge_dir = _knowledge_dir(directory)
    lines: list[str] = []
    for path in _markdown_files(knowledge_dir):
        _assert_safe_file(knowledge_dir, path)
        lines.append(f"{sha256_file(path)}  {path.name}")
    if not lines:
        raise KnowledgeTamperError(f"no .md files in {knowledge_dir}")
    return "\n".join(lines) + "\n"


def write_manifest(directory: Path | None = None, manifest_path: Path | None = None) -> Path:
    knowledge_dir = _knowledge_dir(directory)
    target = manifest_path or default_manifest_path(knowledge_dir)
    target.write_text(generate_manifest(knowledge_dir), encoding="utf-8")
    return target


def parse_manifest(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    if not text.strip():
        raise KnowledgeTamperError("manifest is empty")
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            raise KnowledgeTamperError(f"manifest line {lineno} is malformed")
        digest, name = parts
        digest = digest.lower()
        if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise KnowledgeTamperError(f"manifest line {lineno} has a non-SHA-256 digest")
        safe = _safe_markdown_name(name)
        if safe in entries:
            raise KnowledgeTamperError(f"manifest lists {safe} more than once")
        entries[safe] = digest
    if not entries:
        raise KnowledgeTamperError("manifest has no file entries")
    return entries


def verify(
    directory: Path | None = None,
    manifest_path: Path | None = None,
) -> dict[str, str]:
    knowledge_dir = _knowledge_dir(directory)
    manifest = manifest_path or default_manifest_path(knowledge_dir)
    if manifest.is_symlink():
        raise KnowledgeTamperError(f"refusing symlink manifest {manifest}")
    if not manifest.is_file():
        raise KnowledgeTamperError(f"missing manifest {manifest}")
    expected = parse_manifest(manifest.read_text(encoding="utf-8"))
    on_disk = {path.name: path for path in _markdown_files(knowledge_dir)}
    extras = _unexpected_entries(knowledge_dir, set(expected))
    missing = sorted(set(expected) - set(on_disk))
    unexpected_md = sorted(set(on_disk) - set(expected))
    problems: list[str] = []
    if missing:
        problems.append("missing: " + ", ".join(missing))
    if unexpected_md:
        problems.append("unexpected: " + ", ".join(unexpected_md))
    if extras:
        problems.append("unexpected: " + ", ".join(extras))

    modified: list[str] = []
    for name, digest in expected.items():
        path = on_disk.get(name)
        if path is None:
            continue
        _assert_safe_file(knowledge_dir, path)
        actual = sha256_file(path)
        if not hmac.compare_digest(actual, digest):
            modified.append(name)
    if modified:
        problems.append("modified: " + ", ".join(modified))
    if problems:
        raise KnowledgeTamperError("hash-checked load refused (" + "; ".join(problems) + ")")
    return expected


def load_knowledge(
    directory: Path | None = None,
    manifest_path: Path | None = None,
) -> list[dict[str, str]]:
    knowledge_dir = _knowledge_dir(directory)
    verified = verify(knowledge_dir, manifest_path)
    modules: list[dict[str, str]] = []
    for name in sorted(verified):
        path = knowledge_dir / name
        modules.append(
            {
                "name": name,
                "sha256": verified[name],
                "text": path.read_text(encoding="utf-8"),
                "path": str(path),
            }
        )
    return modules


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive.simulators.knowledge_loader",
        description="Hash-checked loader for operator/knowledge. Not a digital signature.",
    )
    parser.add_argument(
        "command",
        choices=("verify", "load", "generate"),
        help="verify the manifest, load files after verify, or print a fresh manifest",
    )
    parser.add_argument("--dir", dest="directory", default=None)
    parser.add_argument("--write", action="store_true", help="with generate, write SHA256SUMS")
    args = parser.parse_args(argv)
    directory = Path(args.directory) if args.directory else KNOWLEDGE_DIR
    print(BANNER)
    try:
        if args.command == "generate":
            text = generate_manifest(directory)
            if args.write:
                path = write_manifest(directory)
                print(f"wrote {path}")
            sys.stdout.write(text)
            return 0
        if args.command == "verify":
            entries = verify(directory)
            print(f"hash-checked OK ({len(entries)} files)")
            return 0
        modules = load_knowledge(directory)
        print(f"hash-checked loaded {len(modules)} files")
        for module in modules:
            print(f"{module['sha256']}  {module['name']}")
        return 0
    except KnowledgeTamperError as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1


def _knowledge_dir(directory: Path | None) -> Path:
    path = Path(directory) if directory is not None else KNOWLEDGE_DIR
    if not path.is_dir():
        raise KnowledgeTamperError(f"knowledge directory missing: {path}")
    return path


def _markdown_files(directory: Path) -> list[Path]:
    return sorted(path for path in directory.iterdir() if path.is_file() and path.suffix == ".md")


def _unexpected_entries(directory: Path, expected_md: set[str]) -> list[str]:
    extras: list[str] = []
    for path in sorted(directory.iterdir()):
        if path.name == MANIFEST_NAME:
            continue
        if path.name in expected_md and path.suffix == ".md" and path.is_file():
            continue
        extras.append(path.name)
    return extras


def _safe_markdown_name(name: str) -> str:
    if not isinstance(name, str) or not name:
        raise KnowledgeTamperError("manifest entry name is empty")
    candidate = Path(name)
    if candidate.is_absolute() or name != candidate.name:
        raise KnowledgeTamperError(f"manifest entry escapes knowledge dir: {name}")
    if "/" in name or "\\" in name or name in {".", ".."}:
        raise KnowledgeTamperError(f"manifest entry escapes knowledge dir: {name}")
    if not name.endswith(".md"):
        raise KnowledgeTamperError(f"manifest entry is not a .md file: {name}")
    return name


def _assert_safe_file(directory: Path, path: Path) -> None:
    if path.is_symlink():
        raise KnowledgeTamperError(f"refusing symlink {path.name}")
    resolved_dir = directory.resolve()
    resolved = path.resolve()
    if resolved.parent != resolved_dir:
        raise KnowledgeTamperError(f"refusing path outside knowledge dir: {path.name}")
    if not resolved.is_file():
        raise KnowledgeTamperError(f"not a regular file: {path.name}")


if __name__ == "__main__":
    raise SystemExit(main())
