#!/usr/bin/env python3
"""Print standup notes from Linear cycle documents, keeping the last N days.

Input is the markdown of one or more "Stand-ups — Cycle NN" Linear documents
(fetched with Linear MCP `get_document`). Accepts file paths, or `-` for stdin.
A raw tool-result JSON blob also works — the script extracts `content`.

Each section in a document looks like:

    ## <linear-date date="2026-12-03">2026-12-03</linear-date>

    <!-- linear:table-colwidths:239,565 full -->
    | **Person** | **Status** |
    | -- | -- |
    | <user id="…" label="aek" notify /> | * Bullet one<br>* Bullet two |

Output: one block per standup in chronological order, one entry per person
with their bullets indented. Persons with empty status cells are skipped.
Future-dated sections (pre-created templates) and sections with no content
are skipped. Any **Notes** block under a date is printed indented.
"""

import argparse
import json
import re
import sys
from datetime import date, timedelta

SECTION_RE = re.compile(r'## <linear-date date="(\d{4}-\d{2}-\d{2})"')
ROW_RE = re.compile(
    r'^\|\s*<user id="[^"]*"\s+label="([^"]+)"[^>]*?/>\s*\|\s*(.*?)\s*\|$'
)
USER_TAG_RE = re.compile(r'<user id="[^"]*"\s+label="([^"]+)"[^>]*/>')
UNESCAPE_RE = re.compile(r'\\([\\`*_{}\[\]()#+\-.!|>~])')


def extract_markdown(raw):
    """Return document markdown from raw input.

    Accepts the document markdown directly, a raw `get_document` tool-result
    JSON blob (inline or spilled to a file by the harness), or the inner
    document JSON object. JSON envelopes are unwrapped recursively.
    """
    text = raw.strip()
    if text[:1] not in ("{", "["):
        return text
    try:
        blob = json.loads(text)
    except json.JSONDecodeError:
        return text
    if isinstance(blob, list):
        for item in blob:
            if isinstance(item, dict) and item.get("type") == "text":
                return extract_markdown(item["text"])
    if isinstance(blob, dict):
        inner = blob.get("result", blob)  # unwrap JSON-RPC envelope
        if isinstance(inner, dict):
            content = inner.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        return extract_markdown(item["text"])
            if isinstance(inner.get("markdown_content"), str):
                return inner["markdown_content"]
    return text


def clean(text):
    """Unescape Linear markdown escapes and inline user tags (no whitespace changes)."""
    return USER_TAG_RE.sub(r"@\1", UNESCAPE_RE.sub(r"\1", text))


def parse_sections(markdown):
    """Yield (iso_date, section_body) in document order."""
    parts = SECTION_RE.split(markdown)
    # parts: [preamble, date, body, date, body, ...]
    for i in range(1, len(parts), 2):
        yield parts[i], parts[i + 1]


def render_section(body):
    """Render one section body as compact text, or '' if it has no content."""
    out = []
    has_content = False
    in_notes = False
    for line in body.splitlines():
        stripped = line.strip()
        if stripped == "**Notes**":
            in_notes = True
            out.append("  Notes:")
            has_content = True
            continue
        m = ROW_RE.match(line)
        if m and not in_notes:
            label, cell = m.group(1), clean(m.group(2))
            if not cell:
                continue
            cell = cell.replace("<br>", "\n")
            if "\n" in cell or cell.startswith("*"):
                out.append(f"{label}:")
                for cl in cell.splitlines():
                    out.append(f"  {cl.strip()}")
            else:
                out.append(f"{label}: {cell}")
            has_content = True
            continue
        if in_notes and stripped:
            out.append(f"  {clean(line)}")
            has_content = True
    return "\n".join(out) if has_content else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*", default=["-"],
                    help="Document markdown files, or - for stdin")
    ap.add_argument("--days", type=int, default=10,
                    help="Keep standups from the last N days (default 10)")
    args = ap.parse_args()

    chunks = []
    for path in args.files:
        raw = sys.stdin.read() if path == "-" else open(path).read()
        chunks.append(extract_markdown(raw))
    markdown = "\n\n".join(chunks)

    today = date.today()
    keep_from = today - timedelta(days=args.days - 1)
    sections = {}
    for iso, body in parse_sections(markdown):
        d = date.fromisoformat(iso)
        if d > today or d < keep_from:
            continue
        rendered = render_section(body)
        if rendered:
            sections[iso] = rendered  # later files win on duplicate dates

    for iso in sorted(sections):
        print(f"== {iso} ==")
        print(sections[iso])
        print()


if __name__ == "__main__":
    main()
