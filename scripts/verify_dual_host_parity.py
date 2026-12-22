#!/usr/bin/env python3
"""Verify GitHub and Cursor Origin agree on a branch SHA and (optionally) tags.

Read-only: only runs `git ls-remote`. Stdlib only.

Exit codes: 0 = parity verified, 1 = drift/mismatch, 2 = error/unreachable.

Remote convention: github = public GitHub, origin = Cursor Origin mirror.
Defaults come from the current clone's remotes (override names with the
GITHUB_REMOTE / ORIGIN_REMOTE env vars); flags win over everything.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Callable, Dict, List, Optional, Tuple
from urllib.parse import urlsplit, urlunsplit

DEFAULT_GITHUB_URL = "https://github.com/the-Arow-H/iSurvive.git"
LS_REMOTE_TIMEOUT_S = 30
_SHA_RE = re.compile(r"^[0-9a-f]{40}([0-9a-f]{24})?$")

PARITY, DRIFT, ERROR = 0, 1, 2


class ParityError(Exception):
    """Unreachable remote or unparseable output (exit 2)."""


Refs = Dict[str, Dict[str, str]]  # {"heads": {name: sha}, "tags": {name: sha}}


def parse_ls_remote(text: str) -> Refs:
    """Parse `git ls-remote --heads --tags` output.

    Annotated tags list twice (`v1` and `v1^{}`); the peeled commit wins,
    so tag comparison is by the commit the tag resolves to.
    """
    heads: Dict[str, str] = {}
    tags: Dict[str, str] = {}
    peeled: Dict[str, str] = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or not _SHA_RE.match(parts[0]):
            raise ParityError("unparseable ls-remote line %d: %r" % (lineno, line[:80]))
        sha, ref = parts[0], parts[1].strip()
        if ref.startswith("refs/heads/"):
            heads[ref[len("refs/heads/"):]] = sha
        elif ref.startswith("refs/tags/"):
            name = ref[len("refs/tags/"):]
            if name.endswith("^{}"):
                peeled[name[:-3]] = sha
            else:
                tags[name] = sha
    tags.update(peeled)
    return {"heads": heads, "tags": tags}


def compare_refs(github: Refs, origin: Refs, branch: str = "main",
                 check_tags: bool = False) -> dict:
    """Pure comparison. Returns a report dict; report["status"] is parity|drift|error."""
    problems: List[str] = []
    gh_sha = github["heads"].get(branch)
    or_sha = origin["heads"].get(branch)
    report: dict = {
        "branch": {"name": branch, "github": gh_sha, "origin": or_sha, "match": False},
        "problems": problems,
    }
    if gh_sha is None and or_sha is None:
        problems.append("branch %s not found on either host" % branch)
        report["status"] = "error"
        return report
    if gh_sha is None:
        problems.append("branch %s missing on github" % branch)
    elif or_sha is None:
        problems.append("branch %s missing on origin" % branch)
    elif gh_sha != or_sha:
        problems.append("branch %s SHA drift: github %s != origin %s"
                        % (branch, gh_sha[:12], or_sha[:12]))
    else:
        report["branch"]["match"] = True

    if check_tags:
        gt, ot = github["tags"], origin["tags"]
        missing = sorted(set(gt) - set(ot))
        extra = sorted(set(ot) - set(gt))
        mismatched = sorted(t for t in set(gt) & set(ot) if gt[t] != ot[t])
        report["tags"] = {
            "github_count": len(gt), "origin_count": len(ot),
            "missing_on_origin": missing, "extra_on_origin": extra,
            "mismatched": mismatched,
        }
        problems += ["tag %s missing on origin" % t for t in missing]
        problems += ["tag %s only on origin" % t for t in extra]
        problems += ["tag %s points at different commits" % t for t in mismatched]

    report["status"] = "drift" if problems else "parity"
    return report


def exit_code(report: dict) -> int:
    return {"parity": PARITY, "drift": DRIFT}.get(report["status"], ERROR)


def redact_url(url: str) -> str:
    """Drop user:password@ from a URL before printing it."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return "<unparseable-url>"
    if parts.username is None and parts.password is None:
        return url
    host = parts.hostname or ""
    if parts.port:
        host += ":%d" % parts.port
    return urlunsplit((parts.scheme, host, parts.path, parts.query, parts.fragment))


def git_ls_remote(url: str) -> str:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        proc = subprocess.run(
            ["git", "ls-remote", "--heads", "--tags", url],
            capture_output=True, text=True, timeout=LS_REMOTE_TIMEOUT_S, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ParityError("ls-remote failed for %s: %s" % (redact_url(url), type(exc).__name__))
    if proc.returncode != 0:
        raise ParityError("ls-remote exit %d for %s" % (proc.returncode, redact_url(url)))
    return proc.stdout


def _remote_url(name: str) -> Optional[str]:
    try:
        proc = subprocess.run(["git", "remote", "get-url", name],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else None


def resolve_urls(github_url: Optional[str], origin_url: Optional[str]) -> Tuple[str, str]:
    gh = github_url or _remote_url(os.environ.get("GITHUB_REMOTE", "github")) or DEFAULT_GITHUB_URL
    org = origin_url or _remote_url(os.environ.get("ORIGIN_REMOTE", "origin"))
    if not org:
        raise ParityError("no origin URL: pass --origin-url or configure the 'origin' remote")
    return gh, org


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--github-url", help="public GitHub URL (default: 'github' remote, else the-Arow-H/iSurvive)")
    p.add_argument("--origin-url", help="Cursor Origin URL (default: 'origin' remote)")
    p.add_argument("--branch", default="main", help="branch to compare (default: main)")
    p.add_argument("--check-tags", action="store_true", help="also require identical tag sets")
    p.add_argument("--json", action="store_true", help="print a JSON report")
    return p


def format_text(report: dict) -> str:
    b = report["branch"]
    lines = ["branch %s: github=%s origin=%s -> %s" % (
        b["name"], (b["github"] or "-")[:12], (b["origin"] or "-")[:12],
        "match" if b["match"] else "NO MATCH")]
    if "tags" in report:
        t = report["tags"]
        lines.append("tags: github=%d origin=%d" % (t["github_count"], t["origin_count"]))
    lines += ["  - " + p for p in report["problems"]]
    lines.append("RESULT: " + report["status"].upper())
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None,
         fetch: Callable[[str], str] = git_ls_remote) -> int:
    args = build_parser().parse_args(argv)
    try:
        gh_url, or_url = resolve_urls(args.github_url, args.origin_url)
        report = compare_refs(parse_ls_remote(fetch(gh_url)), parse_ls_remote(fetch(or_url)),
                              args.branch, args.check_tags)
        report["github_url"], report["origin_url"] = redact_url(gh_url), redact_url(or_url)
    except ParityError as exc:
        report = {"status": "error", "problems": [str(exc)]}
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif report["status"] == "error" and "branch" not in report:
        print("error: " + report["problems"][0], file=sys.stderr)
    else:
        print(format_text(report))
    return exit_code(report)


if __name__ == "__main__":
    sys.exit(main())
