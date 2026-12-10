---
name: obsidian-notes
description: >-
  Work with the user's Obsidian vault — daily, meeting, project, permanent,
  literature, and fleeting notes. This skill should be used when the user asks
  to capture, log, or note something; take or write up meeting notes; create a
  project note; promote an idea to a permanent note; find or search vault
  content and past decisions; or mentions Obsidian, the vault, daily notes,
  wikilinks, or Zettelkasten. Also defines vault conventions and Tasks-plugin
  syntax for the standup-summary and prioritize-tasks skills.
allowed-tools: Read Write Glob Grep
---

The vault is the user's personal knowledge base — an Obsidian Zettelkasten on iCloud Drive. All notes are plain Markdown files.

## Step 1 — Detect the access path

Two paths reach the vault. Probe before you touch any file.

1. **Obsidian MCP — preferred.** The MCP server drives the running Obsidian desktop app through its Local REST API. Probe with a cheap call: list the vault root with `vault_list`, or call `active_file_get_path`. If it answers, use the MCP for every read and write.
2. **Filesystem — fallback.** If the MCP is down (app closed), operate on the vault folder directly:

   `/Users/jdh/Library/Mobile Documents/iCloud~md~obsidian/Documents/Zettelkasten`

   Read and write plain Markdown files with normal file tools. Obsidian re-reads files when it next gains focus; until then its link graph and metadata are stale. Say so when you write via the filesystem.

Prefer the MCP: it parses frontmatter, resolves wikilinks, and keeps edits structured. `vault_patch` edits one heading, block, or frontmatter key without touching the rest of the note. `vault_get_document_map` shows a note's structure before you read or edit it.

Never edit the `.obsidian/` configuration folder or `Task dashboard.md` (a query view — Step 4).

## Step 2 — Vault map

| Folder | File naming | Template |
|---|---|---|
| `daily-notes/` | `YYYY-MM-DD.md` | `templates/daily-note.md` |
| `meeting-notes/` | `YYYY-MM-DD - Topic.md` | none — mirror a recent note in the folder |
| `project-notes/` | `YYYY-MM-DD - Topic.md` | `templates/project-note.md` |
| `permanent-notes/` | `Topic.md` — Title Case concept name | `templates/permanent-note.md` |
| `literature-notes/` | `@author_topic_year.md` — Zotero citation key | `templates/literature-note.md` |
| `templates/` | note templates | — |
| `index/` | index notes, `zotero-references.bib` | — |

The vault root also holds `Task dashboard.md` and occasional loose drafts the user files later.

Note types:

- **Daily note** — the day's log. Sections: `## Today` (a Tasks query), `## Capture`, `## Notes & Ideas`, `## Links`. The default destination when the user says "add/note/log this" without a target.
- **Fleeting note** — a raw capture stub; the template ships frontmatter only. No dedicated folder: capture fleeting content into today's daily note `## Capture` unless the user asks for a standalone note.
- **Meeting note** — one per meeting, named by date and topic. No template exists; read the most recent note in `meeting-notes/` and follow its structure. Record action items as Tasks (Step 4).
- **Project note** — one per active project, dated when work starts. Link it to and from related project and permanent notes.
- **Permanent note** — evergreen concept note. One concept per note, Title Case name, dense `[[wikilinks]]`. Promote settled ideas from daily, fleeting, or literature notes.
- **Literature note** — one per paper, named by Zotero key. Frontmatter carries `title`, `authors`, `venue`, `year`, `url`, `zotero`.

`templates/preamble.md` is a LaTeX macro block (`\vx`, `\vy`, `\vz`, `\vtheta`, `\vphi`) for math-heavy notes.

## Step 3 — Create a note from its template

Read the template at runtime. Do not recreate it from memory — the user edits templates.

1. Read the matching template from `templates/` (Step 2 table).
2. Replace the `{{date}}` and `{{date:FORMAT}}` tokens with the current date.
3. Keep `created` and `created_by` as the template ships them; fill `created` with the resolved timestamp.
4. `links` takes one quoted wikilink per item: a single link as `links: "[[Note]]"`, several as a YAML list (`- "[[Note A]]"`, `- "[[Note B]]"`). Never join several links in one string; Obsidian then shows the brackets as text.
5. Write the note to the path from the naming column. `vault_write` creates parent folders as needed.

## Step 4 — Tasks

Tasks are `- [ ]` checkboxes in any note — mostly daily and project notes — with Tasks-plugin emoji metadata:

| Syntax | Meaning |
|---|---|
| `- [ ]` / `- [x]` | open / done |
| `📅 YYYY-MM-DD` | due date |
| `⏫` / `🔼` / `🔽` | high / medium / low priority |
| `🔁 every day` | recurrence |
| `✅ YYYY-MM-DD` | done date |

`Task dashboard.md` at the vault root aggregates tasks via Tasks queries. The data lives in the notes; the dashboard is a view. Never edit it.

## Step 5 — Common workflows

### Capture ("add this to my notes", "log it")
Append a list item to today's daily note under `## Capture`. Create the daily note from its template if it is missing. MCP: `vault_get_document_map`, then `vault_patch` with `targetType: heading` and the `Capture` heading path from the map.

### New meeting note
1. Name: `meeting-notes/YYYY-MM-DD - Topic.md`.
2. No template — read the most recent note in the folder and follow its structure.
3. Record action items as Tasks with `📅` due dates when known.

### New project note
Create from `templates/project-note.md`, dated today. Wikilink it from today's daily note `## Links`.

### Promote to a permanent note
1. Distill the idea into one concept; name the note in Title Case.
2. Create from `templates/permanent-note.md`; link related permanent notes with `[[wikilinks]]`.
3. Link the new note from its source note (daily, project, literature) so the graph stays connected.

### Find
- Text search: `search_simple`; filesystem: grep the vault folder.
- Metadata (tags, frontmatter, dates): `search_query` — a JsonLogic query over each note's `path`, `tags`, `frontmatter`, and `stat`. Example — notes tagged `infra`: `{"in": ["infra", {"var": "tags"}]}`.
- Read sections, not whole files: `vault_get_document_map` first, then targeted `vault_read`.
- Cite what you found with the note path and heading.

## Markdown in the vault

Write Obsidian Flavored Markdown: `[[wikilinks]]` between notes, `![[embeds]]`, `> [!callouts]`, frontmatter properties. Load the `obsidian-markdown` skill for the full syntax reference.

Use `[[wikilinks]]`, not file paths, to reference other notes: they resolve by file name anywhere in the vault and survive renames. Use standard links only for external URLs.

## Related skills

- `standup-summary` and `prioritize-tasks` extract Tasks with their bundled scripts; this skill is their source of vault knowledge.
- `obsidian-markdown` (vendored) — full Obsidian Flavored Markdown syntax.
