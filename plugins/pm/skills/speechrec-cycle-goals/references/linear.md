# Linear Cycle, Ticket, and Goals-Document Queries

## Team

- Team name: Speech Recognition
- Team ID: `70db986a-d0a7-40fe-8894-132948e77ebe`

## Get cycles

Fire all three `list_cycles` calls in parallel:

| Call | Returns |
|---|---|
| `list_cycles(teamId: "70db986a-d0a7-40fe-8894-132948e77ebe", type: "previous")` | Previous cycle |
| `list_cycles(teamId: "70db986a-d0a7-40fe-8894-132948e77ebe", type: "current")` | Current cycle |
| `list_cycles(teamId: "70db986a-d0a7-40fe-8894-132948e77ebe", type: "next")` | Next cycle |

Map the results by start dates: **upcoming** is the next cycle to start (the cycle you draft goals for), and **outgoing** is the most recent cycle that started before the upcoming one. At cycle start, current = upcoming and previous = outgoing; mid-cycle, current = outgoing and next = upcoming.

If the user named the cycle explicitly (e.g. "draft goals for Juno"), query that cycle by name instead of using previous/current/next.

## List issues per cycle

```python
list_issues(
  team: "Speech Recognition",
  cycle: "<cycle name>",
  limit: 250,
  fields: ["title", "status", "statusType", "priority",
           "assignee", "project", "labels", "url", "completedAt"]
)
```

Run this for both the outgoing cycle (required) and the upcoming cycle (optional — tickets already scoped tell you what's planned vs. aspirational).

## Goals documents

One `Goals (YY.NN)` document per SR cycle, team SR: `YY` is the two-digit year the cycle starts in, `NN` is the cycle number (e.g. cycle 43 starting 2026-12-06 → `Goals (26.43)`). Documents for cycles that exist in Linear are attached to that cycle. The team's Linear cycles start at 29, so the older backported documents (`Goals (25.05)`–`Goals (26.28)`) are standalone team documents. Content is flat markdown: one `### N. <title>` header per goal in order, optionally followed by a short factual paragraph (ticket IDs, what shipped vs. pending, target dates).

### Locating a cycle's Goals document

The Linear API cannot filter documents by cycle, so discover by title:

1. Compute the title from the cycle's `number` and the two-digit year of its `startsAt`.
2. `list_documents` with `query: "Goals ("`, `fields: ["id", "title", "url"]` → pick the result whose title is exactly `Goals (YY.NN)`.
3. `get_document` to read its content.

### Writing the draft into the Goals document

Write the draft into the upcoming cycle's document with `save_document`, gated by who owns the current content:

- Document missing: create it with `title: "Goals (YY.NN)"`, `cycle: NN`, `team: "SR"`. For a cycle that doesn't exist in Linear, pass `team: "SR"` alone — the document becomes a standalone team document.
- Document exists, written by this session earlier: re-read it with `get_document` and compare with the session's last write. Unchanged → pass its `id` with the new `content`; overwrites are expected. Edited in the meantime → warn, show the edits, and ask before overwriting.
- Document exists, not written by this session: do not write. Warn that it already holds content, show it, and ask for confirmation to replace. On confirmation, pass its `id` with the new `content`.
- Content format: one `### N. <title>` header per goal in order, the goal's 1-2 factual sentences as a paragraph beneath. Write ticket IDs as plain `SR-XXXX` text — Linear links them to the issues automatically.
- When the user asks for changes later, rewrite the document under the same rules.

## Interpreting results

Group outgoing cycle's issues by `project` — that grouping maps to goal-level themes in the Goals document. For each theme, note:

| Status type | Meaning for goal drafting |
|---|---|
| Done | Shipped — carry forward only if flagged as ongoing |
| In Progress / In Review / In QA | Still active — carry forward phrased as what's still needed |
| Todo | Planned but not started — carry forward as-is or merge into a broader theme |

Cross-reference against the outgoing cycle's Goals document. Where they diverge — something planned but never started, or something shipped that wasn't originally a stated goal — surface it.
