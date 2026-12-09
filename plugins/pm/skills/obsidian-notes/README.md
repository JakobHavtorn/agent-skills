# obsidian-notes

Work with the user's Obsidian vault — daily, meeting, project, permanent, literature, and fleeting notes. Defines vault conventions, naming, templates, and Tasks-plugin syntax, and routes access through the Obsidian MCP when the desktop app is running.

## What it does

Maps the vault (folders, file naming, templates), captures content into the right note type, creates notes from their templates at runtime, documents Tasks checkbox metadata, and prefers the Obsidian MCP over filesystem edits with a filesystem fallback when the app is closed. Single source of vault knowledge for `standup-summary` and `prioritize-tasks`.

## Triggers

- "add this to my notes", "log it to my daily note"
- "take meeting notes", "write up the meeting"
- "create a project note", "promote this to a permanent note"
- "find what I wrote about X in my vault"

## Prerequisites

- Obsidian desktop app with the Local REST API plugin (Obsidian MCP server configured), or direct filesystem access to the vault
- The `obsidian-markdown` skill (vendored, `obsidian` plugin) for full Obsidian Flavored Markdown syntax

## Platform

Works on **CLI-based agents** (Claude Code, OpenCode, etc.) with the Obsidian MCP configured; falls back to plain file access when the app is closed.

## Setup

```bash
# Choose team-productivity when prompted.
npx plugins add JakobHavtorn/agent-skills

# Or install just this skill
npx skills add JakobHavtorn/agent-skills --skill obsidian-notes
```

See the [main README](../../../../README.md) for more installation options.
