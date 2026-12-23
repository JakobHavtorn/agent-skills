# recap

Recap the current conversation for a user who returns after a gap. The skill re-checks the live state of every artifact the thread touched, then writes a self-contained summary.

## What it does

1. Harvests the thread: goal, artifacts with their last known state, decisions, open questions, planned next steps.
2. Re-queries each artifact live: PRs and CI (`gh`), Linear tickets, Slack threads, branches, worktrees, unpushed and uncommitted changes.
3. Marks what changed since the last turn and gives a verdict: Done, Blocked or Not done.
4. Writes a one-screen recap with absolute dates and full links, and no references to earlier turns.
5. Offers one next action: the next step, a nudge, or cleanup of worktrees and branches.

## Triggers

- "are we done here?", "where were we?", "catch me up"
- "what did we do here?", "where did we leave that?"
- "status?", "merged?", "what is our PR?", "did you push everything?"
- "which follow-ups are still open?"
- "remind yourself about the X work we did earlier"

## Related skills

- `handoff`: you run it **before** you leave; it writes a document for another agent.
- `recap`: you run it **when you return**; it checks live state and writes for you.
- `standup-summary`: activity across Linear and Slack in a time window, not one thread.

## Prerequisites

None are required. Each one adds live checks:

- `gh` CLI, authenticated, for PRs and CI runs
- Linear MCP server for tickets
- Slack MCP server for threads
- `obsidian-notes` skill, to save the recap to the daily note on request

Artifacts the skill cannot query show as "not checked".

## Platform

Works on CLI-based agents (Claude Code, OpenCode, omp).

## Setup

```bash
npx skills add JakobHavtorn/agent-skills --skill recap
```

See the [main README](../../../../README.md) for more installation options.
