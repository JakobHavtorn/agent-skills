---
name: speechrec-cycle-goals
description: >-
  Draft the cycle goals for the Speech Recognition (SR) team's upcoming
  Linear cycle by reviewing the outgoing cycle's Goals document and ticket
  status in Linear plus the last two weeks of relevant Slack discussion. This
  skill should be used when the user wants to fill in, draft, or update the
  goals in the upcoming cycle's "Goals (YY.NN)" Linear document, wants help
  preparing for cycle/sprint planning, asks "what should our goals be for
  [cycle name]", or references drafting cycle goals biweekly / every two
  weeks / for the next cycle. Draft the goals for the user to review and
  write them into the upcoming cycle's "Goals (YY.NN)" Linear document —
  asking first when it already holds content the session did not write;
  update the document when the user asks for changes.
allowed-tools: Bash(date:*) Read
---

## What this produces

A numbered list of cycle goals for the upcoming SR cycle, written in the same lean, factual style the team already uses in its `Goals (YY.NN)` Linear documents: a bold title line per goal, followed by at most one or two sentences of concrete status (ticket IDs, what shipped vs. what's pending, target dates) — no commentary, no hedging, no "this might be worth considering" framing. If there's nothing concrete to report yet for a goal, leave it as a title with no body rather than inventing filler.

Return the drafted list in the conversation for the user to review, then write it into the upcoming cycle's `Goals (YY.NN)` document. Creating the document, and overwriting a draft this session wrote earlier, need no asking. Replacing content this session did not write, or that the user edited in the meantime, needs the user's confirmation first. The user edits the draft in Linear (they often will, e.g. cutting explanatory commentary down to bare facts) or asks for changes — update the document when they do, under the same rules.

## Why this workflow

Cycle goals for the next cycle are really a synthesis of three things that don't live in one place: what the outgoing cycle's Goals document said it would do (Linear), what actually happened to the tickets underlying that plan (Linear), and what the team has been discussing, deciding, and hitting friction on in the last couple weeks (Slack) — including any informal "goals for next cycle" post someone on the team may have already written up. Pulling only from the Goals documents or only from the tickets misses either the intent or the ground truth; pulling only from Slack misses the structure. This skill exists to triangulate all three quickly, biweekly, at the start of each cycle.

## Defaults

| Parameter | Default | Notes |
|---|---|---|
| Slack lookback | 14 days | Compute via `date -d '14 days ago' +%s` (Linux) or `date -v-14d +%s` (macOS) |
| Linear team | Speech Recognition (ID `70db986a-d0a7-40fe-8894-132948e77ebe`) | Hardcoded — this skill is SR-only |
| Linear issue limit | 250 | Covers a full cycle's worth of issues |
| Goals documents | Outgoing + upcoming + 1-2 older | Older documents double as style reference |
| Cycle selection | Upcoming = the next cycle to start; outgoing = the most recent cycle that started before it | Override if user names the cycle explicitly |
| Output | Draft in conversation, written into the upcoming cycle's `Goals (YY.NN)` document | Asks before replacing content the session did not write or the user edited |

## Step 1 — Detection flow

Check that both MCP integrations are available. If either is missing, fail immediately and report the failure — both sources are required, no degradation.

Attempt one lightweight call per source:

| Source | Test call | Pass condition |
|---|---|---|
| Linear | `list_cycles(teamId: "70db986a-d0a7-40fe-8894-132948e77ebe", type: "current")` | Returns a cycle object without error |
| Slack | `slack_search_channels` with `query: "speech-recognition"` | Returns results without error |

If either call fails, stop and return the failure template (see Output — failure).

## Step 2 — Gather all data in parallel

Fire the data sources in parallel — dispatch a subagent per source. They have no dependencies on each other. If a source returns no data or errors, fail completely and report.

### 2a. Linear — Goals documents

See `references/linear.md` for the `Goals (YY.NN)` document convention, discovery queries, and content format.

Fetch the outgoing cycle's Goals document (what the team intended), the upcoming cycle's Goals document if one exists (check whether it already holds a draft), and 1-2 older cycles' Goals documents as style reference. Note the upcoming cycle's document ID if it exists, for write-back.

**Gate:** If `list_documents` returns no `Goals (…)` documents at all, fail — report "Linear returned no Goals documents." If only the outgoing cycle's document is missing, note it and draft from ticket status and Slack alone.

### 2b. Linear — Cycle and ticket status

See `references/linear.md` for team ID, cycle query calls, issue listing, and how to interpret results.

Get cycles (previous, current, next in parallel), then list issues for the outgoing cycle (optionally the upcoming cycle too). Group outgoing cycle's issues by `project` to map them to goal-level themes.

**Gate:** If `list_cycles` returns no cycles or `list_issues` returns zero issues, fail — report "Linear returned no cycle or issue data for the outgoing cycle."

### 2c. Slack — Last two weeks of discussion

See `references/slack.md` for channel descriptions, reading strategy, and subagent instructions.

Fire all four `slack_read_channel` calls in parallel with a 14-day lookback. For large responses, use `scripts/slice_file.py` to chunk and dispatch subagents — one per channel, run in parallel.

**Gate:** If all four channels return zero messages, fail — report "Slack returned no messages in any of the four SR channels for the last 14 days."

## Step 3 — Draft the goals

Synthesize all gathered data into a numbered list. For each goal:

1. **Bold title** — short, action-oriented (e.g. "Ship word-level timestamps to prod", "Decide on decoder keyterm biasing (GPU-PB) approach", "Initiate the vocabulary endpoint").
2. Optionally, one or two factual sentences: concrete ticket IDs hyperlinked to their Linear URL (e.g. [SR-2864](https://linear.app/corti/issue/SR-2864/return-and-store-word-level-transcripts-when-returnatomic-is-true)), what's shipped vs. pending, and a target date if one was actually stated somewhere (don't invent one). Leave this blank if you don't have anything concrete — a title-only goal is normal and expected when work is just starting. The Linear `list_issues` response includes a `url` field per issue — use it.

What to leave out, because the team consistently edits it out when it appears: recommendations ("worth flagging", "your call on whether..."), hedging about whether something belongs on the list, meta-commentary about sequencing or dependencies between goals, and any framing of an item as a "decision point" rather than just stating what the decision is and what it's waiting on. Say only what is currently true. If Slack surfaced an explicit next-cycle goal that neither the Goals documents nor Linear tickets reflect yet, include it as a normal numbered goal — don't caveat it as new or uncertain, and don't second-guess whether it belongs.

Carry forward goals from the outgoing cycle whose underlying Linear tickets aren't Done yet, phrased as what's still needed to finish them. Add new goals surfaced from Slack discussion (especially anything explicitly framed as a next-cycle goal). Leave out anything that's fully Done in Linear and wasn't otherwise flagged as ongoing.

Cross-reference the outgoing cycle's Goals document (what the team intended) against the Linear ticket states (what actually happened). Where they diverge — something planned but never started, or something shipped that wasn't originally a stated goal — surface it.

## Step 4 — Write the draft and return

### Output — success

```
1. **Outgoing cycle**: <cycle name>
2. **Upcoming cycle**: <cycle name>
3. **Draft cycle goals**:

   <numbered list — bold title per goal, optionally 1-2 factual sentences>

4. **Sources consulted**:
   - Linear goals: <N> Goals documents fetched; outgoing cycle's goals reviewed; <N> older documents used as style reference
   - Linear tickets: <N> issues in outgoing cycle, grouped into <N> project themes; <N> issues already scoped to upcoming cycle
   - Slack: 4 channels read over 14 days; <summary of key signals found>
5. **Written to**: <link to the upcoming cycle's Goals (YY.NN) document> — created, updated, or not written (awaiting confirmation to replace; say why)
6. **Next steps**:
   - Review the draft in the document
   - If the write awaits confirmation, confirm or reject the replace
   - Tell me what to change and I'll update the document
```

### Output — failure

```
1. **Status**: failed
2. **Step failed**: <step number and name>
3. **Error**: <what went wrong — which source failed and why>
4. **What was gathered**: <brief summary of any data retrieved before the failure>
5. **Next steps**: <action to resolve — e.g. "Check that the Linear MCP integration is connected and the workspace is accessible">
```

After a successful draft, write it into the upcoming cycle's `Goals (YY.NN)` document with `save_document`. Who owns the document's current content gates the write:

- **Missing document** — create it: `title: "Goals (YY.NN)"`, `cycle: NN`, `team: "SR"`.
- **Written by this session earlier** — re-read it with `get_document` and compare with the session's last write. Unchanged → overwrite with the new draft; overwrites are expected. Changed since (the user edited in the meantime) → show the edits, warn, and ask before overwriting.
- **Not written by this session** — any document the session did not itself write earlier in this conversation. Never overwrite without asking: warn that it already holds content, show it, and write only after the user confirms.

The content is flat markdown matching the team's Goals documents: one `### N. <title>` header per goal in order, with the goal's 1-2 factual sentences as a paragraph beneath. When the user asks for changes, rewrite under the same rules. If the run failed, write nothing. See `references/linear.md` for the convention and write-back details.

## Reference Files

- `references/linear.md` — Linear team ID, cycle and ticket queries, the `Goals (YY.NN)` document convention and content format, and write-back instructions
- `references/slack.md` — Slack channel descriptions, reading strategy, large-response handling, and subagent extraction instructions
