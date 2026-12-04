# Linear Standup Documents

Where standup notes live and how to find them.

## Convention

- One document per Speech Recognition cycle, attached to that cycle: title `Stand-ups — Cycle NN` (e.g. `Stand-ups — Cycle 42`), team `SR` (API & ML › Speech Recognition).
- Each document holds one section per standup: a `## <linear-date date="YYYY-MM-DD">` header, a Person/Status table with one row per participant (`<user id="…" label="name" />` mentions, bullets joined by `<br>`), and occasionally a **Notes** block for follow-up points.
- Standups from before the team used cycles (Oct 2025 – May 2026) live in `Stand-ups archive (Oct 2025 – May 2026)`, attached to the SR team.

## Locating a cycle's document

The Linear API cannot filter documents by cycle, so discover by title:

1. `list_cycles` with `teamId: "SR"`, `type: "current"` (or omit `type` for the full list) → cycle `number` N and its dates.
2. `list_documents` with `query: "Stand-ups Cycle N"`, `fields: ["id", "title", "url"]` → pick the result whose title is exactly `Stand-ups — Cycle N`.
3. Fallback when no exact title match exists: `list_documents` with `query: "Stand-ups"`, `orderBy: "updatedAt"`, then `get_document` the newest candidates and keep the document whose `<linear-date` headers fall inside the cycle's date range.

## Creating the document for a new cycle

`save_document` with `title: "Stand-ups — Cycle NN"`, `cycle: NN`, `team: "SR"`, and one Person/Status table per standup. Copy the person rows from the previous cycle's document — the rows are `<user id="…" label="name" />` mentions, and new joiners are added by mentioning them in the Linear editor first.
