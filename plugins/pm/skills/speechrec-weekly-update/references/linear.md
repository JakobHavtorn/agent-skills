# Linear Cycle Documents

Where the SR team's cycle goals and standup notes live, and how to find them. The Linear API cannot filter documents by cycle, so discover both kinds by title.

## Goals documents

- One `Goals (YY.NN)` document per Speech Recognition cycle, attached to that cycle: `YY` is the two-digit year the cycle starts in, `NN` is the cycle number (e.g. cycle 43 starting 2026-12-06 → `Goals (26.43)`), team `SR` (API & ML › Speech Recognition).
- Content is flat markdown: one `### N. <title>` header per goal in order, optionally followed by a short factual paragraph (ticket IDs, what shipped vs. pending, target dates).
- The `speechrec-cycle-goals` skill drafts these goals at the start of each cycle.

### Locating a cycle's Goals document

1. `list_cycles` with `teamId: "SR"` (omit `type` for the full list) → the target cycle's `number` (N) and `startsAt`. The document title is `Goals (YY.NN)`: `YY` is the two-digit year of that cycle's `startsAt`, `NN` is N. Derive each target cycle's year from its own `startsAt` — cycles around New Year do not share a year.
2. `list_documents` with `query: "Goals ("`, `fields: ["id", "title", "url"]` → pick the result whose title is exactly `Goals (YY.NN)`.
3. `get_document` to read its content.

## Standup documents

- One document per Speech Recognition cycle, attached to that cycle: title `Stand-ups (YY.NN)` — `YY` is the two-digit year the cycle starts in, `NN` is the cycle number (e.g. `Stand-ups (26.42)`), team `SR` (API & ML › Speech Recognition).
- Each document holds one section per standup: a `## <linear-date date="YYYY-MM-DD">` header, a Person/Status table with one row per participant (`<user id="…" label="name" />` mentions, bullets joined by `<br>`), and occasionally a **Notes** block for follow-up points.
- Standups from before the team used cycles (Oct 2025 – May 2026) live in `Stand-ups archive (Oct 2025 – May 2026)`, attached to the SR team.

### Locating a cycle's standup document

The Linear API cannot filter documents by cycle, so discover by title:

1. `list_cycles` with `teamId: "SR"` (omit `type` for the full list) → the target cycle's `number` (N) and `startsAt`. The document title is `Stand-ups (YY.NN)`: `YY` is the two-digit year of that cycle's `startsAt`, `NN` is N (e.g. cycle 42 starting 2026-11-22 → `Stand-ups (26.42)`). Derive each target cycle's year from its own `startsAt` — cycles around New Year do not share a year.
2. `list_documents` with `query: "Stand-ups"`, `fields: ["id", "title", "url"]` → pick the result whose title is exactly `Stand-ups (YY.NN)`.
3. Fallback when no exact title match exists: `list_documents` with `query: "Stand-ups"`, `orderBy: "updatedAt"`, then `get_document` the newest candidates and keep the document whose `<linear-date` headers fall inside the cycle's date range.

### Creating the standup document for a new cycle

`save_document` with `title: "Stand-ups (YY.NN)"` (`YY` from the new cycle's start year), `cycle: NN`, `team: "SR"`, and one Person/Status table per standup. Copy the person rows from the previous cycle's document — the rows are `<user id="…" label="name" />` mentions, and new joiners are added by mentioning them in the Linear editor first.
