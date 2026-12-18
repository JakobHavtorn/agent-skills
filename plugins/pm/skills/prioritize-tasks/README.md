# prioritize-tasks

Builds a single prioritized task list by combining active issue-tracker tickets, tasks committed to in Slack, and the user's Obsidian task dashboard. Output is grouped into Now/Next/Later tiers and delivered in the terminal and as a Slack DM.

## What it does

Pulls from three sources — the issue tracker (active assigned issues; the `Issue tracker` section of the current repo's `AGENTS.md` names it, Linear at Corti), Slack (messages where the user committed to do something), and the Obsidian vault (tasks managed with the Tasks plugin) — then deduplicates, ranks, and groups them into Now/Next/Later tiers. Sends the result as a Slack DM to the user. Items without a ticket can be turned into issues through the issue tracker the current repo's `AGENTS.md` names (at Corti: the SR Home Repo's `sr-linear` skill).

## Triggers

- "prioritize tasks", "what should I work on"
- "task list", "prioritize my work"
- "what's on my plate"

## Prerequisites

- Issue tracker access — the repo's `AGENTS.md` `Issue tracker` section names it (Linear via the Linear MCP at Corti)
- Slack MCP server configured
- Obsidian vault with Tasks plugin (vault conventions defined by the `obsidian-notes` skill, same plugin)
- `parse_slack_overflow.py` and `extract_obsidian_tasks.py` helper scripts (bundled)

## Platform

Works on **CLI-based agents** (Claude Code, OpenCode, etc.) with Linear and Slack MCP access.

## Setup

```bash
# Choose team-productivity when prompted.
npx plugins add JakobHavtorn/agent-skills

# Or install just this skill
npx skills add JakobHavtorn/agent-skills --skill prioritize-tasks
```

See the [main README](../../../../README.md) for more installation options.
