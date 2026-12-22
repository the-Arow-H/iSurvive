"""Minimal Markdown-to-HTML for offline guide export (stdlib only)."""

from __future__ import annotations

import html
import re

_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_HR = re.compile(r"^(?:-{3,}|\*{3,}|_{3,})\s*$")
_UL = re.compile(r"^(\s*)([-*+])\s+(.*)$")
_OL = re.compile(r"^(\s*)(\d+)[.)]\s+(.*)$")
_TABLE_DIV = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
_FENCE = re.compile(r"^```")
_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
_SAFE_HREF = re.compile(r"^(https?:|mailto:|#|/|\./|\.\./)", re.I)


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    meta: dict[str, str] = {}
    for raw in lines[1:end]:
        if ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        meta[key.strip()] = value.strip()
    body = "\n".join(lines[end + 1 :])
    if text.endswith("\n"):
        body += "\n"
    return meta, body


def markdown_to_html(text: str) -> str:
    _meta, body = split_frontmatter(text)
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if _FENCE.match(line.strip()):
            i, block = _read_fence(lines, i)
            out.append(block)
            continue
        heading = _HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            i += 1
            continue
        if _HR.match(line.strip()) and not line.strip().startswith("|"):
            out.append("<hr>")
            i += 1
            continue
        if line.lstrip().startswith(">"):
            i, block = _read_blockquote(lines, i)
            out.append(block)
            continue
        if _is_table_start(lines, i):
            i, block = _read_table(lines, i)
            out.append(block)
            continue
        if _UL.match(line) or _OL.match(line):
            i, block = _read_list(lines, i)
            out.append(block)
            continue
        i, block = _read_paragraph(lines, i)
        out.append(block)
    return "\n".join(out)


def _inline(text: str) -> str:
    codes: list[str] = []

    def stash_code(match: re.Match[str]) -> str:
        codes.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00C{len(codes) - 1}\x00"

    work = _CODE.sub(stash_code, text)
    work = html.escape(work)

    def restore_link(match: re.Match[str]) -> str:
        label = match.group(1)
        href = html.unescape(match.group(2)).strip()
        if not _SAFE_HREF.match(href) or href.lower().startswith("javascript:"):
            return label
        return f'<a href="{html.escape(href, quote=True)}">{label}</a>'

    work = _LINK.sub(restore_link, work)
    work = _BOLD.sub(r"<strong>\1</strong>", work)
    work = _ITALIC.sub(r"<em>\1</em>", work)
    for idx, code in enumerate(codes):
        work = work.replace(f"\x00C{idx}\x00", code)
    return work


def _read_fence(lines: list[str], start: int) -> tuple[int, str]:
    i = start + 1
    body: list[str] = []
    while i < len(lines) and not _FENCE.match(lines[i].strip()):
        body.append(lines[i])
        i += 1
    if i < len(lines):
        i += 1
    escaped = html.escape("\n".join(body))
    return i, f"<pre><code>{escaped}</code></pre>"


def _read_blockquote(lines: list[str], start: int) -> tuple[int, str]:
    chunk: list[str] = []
    i = start
    while i < len(lines) and (lines[i].lstrip().startswith(">") or (chunk and not lines[i].strip())):
        raw = lines[i]
        if raw.lstrip().startswith(">"):
            stripped = raw.lstrip()[1:]
            if stripped.startswith(" "):
                stripped = stripped[1:]
            chunk.append(stripped)
        else:
            chunk.append("")
        i += 1
        if i < len(lines) and not lines[i].strip() and i + 1 < len(lines) and not lines[i + 1].lstrip().startswith(">"):
            break
    inner = markdown_to_html("\n".join(chunk))
    return i, f"<blockquote>{inner}</blockquote>"


def _is_table_start(lines: list[str], i: int) -> bool:
    if i + 1 >= len(lines):
        return False
    return "|" in lines[i] and bool(_TABLE_DIV.match(lines[i + 1]))


def _split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in text.split("|")]


def _read_table(lines: list[str], start: int) -> tuple[int, str]:
    header = _split_row(lines[start])
    i = start + 2
    rows: list[list[str]] = []
    while i < len(lines) and "|" in lines[i] and lines[i].strip():
        rows.append(_split_row(lines[i]))
        i += 1
    parts = ["<div class='tw'><table><thead><tr>"]
    parts.extend(f"<th>{_inline(cell)}</th>" for cell in header)
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for idx in range(len(header)):
            cell = row[idx] if idx < len(row) else ""
            parts.append(f"<td>{_inline(cell)}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table></div>")
    return i, "".join(parts)


def _list_match(line: str) -> tuple[str, int, str] | None:
    ul = _UL.match(line)
    if ul:
        return "ul", len(ul.group(1).replace("\t", "  ")), ul.group(3)
    ol = _OL.match(line)
    if ol:
        return "ol", len(ol.group(1).replace("\t", "  ")), ol.group(3)
    return None


def _read_list(lines: list[str], start: int) -> tuple[int, str]:
    first = _list_match(lines[start])
    assert first is not None
    kind, base_indent, _ = first
    items: list[str] = []
    i = start
    while i < len(lines):
        match = _list_match(lines[i])
        if match is None:
            if lines[i].strip() and (lines[i].startswith(" ") or lines[i].startswith("\t")) and items:
                items[-1] += " " + lines[i].strip()
                i += 1
                continue
            break
        item_kind, indent, content = match
        if indent < base_indent:
            break
        if indent > base_indent:
            nested_start = i
            nested_indent = indent
            nested_lines: list[str] = []
            while i < len(lines):
                nested = _list_match(lines[i])
                if nested is None:
                    if lines[i].strip() and (lines[i].startswith(" ") or lines[i].startswith("\t")):
                        nested_lines.append(lines[i])
                        i += 1
                        continue
                    break
                if nested[1] < nested_indent:
                    break
                nested_lines.append(lines[i])
                i += 1
            nested_html = _read_list(nested_lines, 0)[1] if nested_lines else ""
            if items:
                items[-1] += nested_html
            else:
                items.append(nested_html)
            continue
        if item_kind != kind and indent == base_indent:
            break
        items.append(_inline(content))
        i += 1
    tag = "ul" if kind == "ul" else "ol"
    body = "".join(f"<li>{item}</li>" for item in items)
    return i, f"<{tag}>{body}</{tag}>"


def _read_paragraph(lines: list[str], start: int) -> tuple[int, str]:
    chunk = [lines[start].strip()]
    i = start + 1
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            break
        if (
            _HEADING.match(line)
            or _HR.match(line.strip())
            or line.lstrip().startswith(">")
            or _FENCE.match(line.strip())
            or _UL.match(line)
            or _OL.match(line)
            or _is_table_start(lines, i)
        ):
            break
        chunk.append(line.strip())
        i += 1
    return i, f"<p>{_inline(' '.join(chunk))}</p>"
