---
name: speechrec-weekly-update
description: >-
  Composes the pre-read status update for the weekly Speech Recognition sync
  call, ready to post in the team Slack channel. Gathers context from the
  previous status post, Linear cycle goals, Linear project updates,
  recent standup notes, and recent messages in the internal Speech
  Recognition channel. This skill should be used when the user asks for the
  weekly Speech Recognition status update, sync call pre-read, or weekly
  status post.
allowed-tools: Bash(python:*) Bash(python3:*) Read
---

## Overview

Generate a pre-read status update for the weekly Speech Recognition sync call, ready to post in the team Slack channel. The message covers: a combined status & goals section (current in-progress items annotated with their forward-looking goal), priority topics for discussion, and other notes.

---

## Step 1 — Determine the meeting date

Today's date is available as `currentDate` in the system context.

The weekly call is on Tuesday afternoons. If today is not Tuesday, the meeting date is this coming Tuesday. If today is Tuesday, the meeting date is today. Calculate the exact next meeting date and use it in the message title.

---

## Step 2 — Fetch context

Run the following steps to gather context for the status update. Delegate each step (2a-d) to its own parallel subagent.

### 2a. Previous status message and message history (Slack)

**Used for:** contextualization of this update – allows this update to build on (not repeat) the previous one.

**Part 1:** Read the most recent status update thread from the public Speech Recognition team channel using MCPs `slack_search_public_and_private` and `slack_read_thread`:
- `channel_id`: `C08SF3A0B4L`
- Run a single search with `slack_search_public_and_private` using structured parameters (not a single query string): `keywords: ["Preparation", "Weekly", "SpeechRec"]`, `filters: "in:<#C08SF3A0B4L>"`, `natural_language_query: ""`.
- From the results, pick the single most recent message that reads like a weekly pre-read (contains a status update section and discussion topics). Fetch that thread with `slack_read_thread` using the `message_ts` parameter (NOT `thread_ts`). Echo the thread back to the user as well as a link to the message.
- If no results are found, stop the job and return to the user letting them know and asking them to provide the status message content directly, or continue without the message.
- While scanning results for the previous pre-read, also note recent customer/partner feedback or competitive findings posted in the public channel — customer-facing staff deliver these to the public channel, not the internal one, and the same search surfaces them. Fetch such threads with `slack_read_thread` in the follow-up turn; they are prime **Priority topics** material.

**Part 2:** Read messages posted in the internal Speech Recognition team channel since the last sync meeting using MCP `slack_read_channel`:
- `channel_id`: `C08S4B4H5DL`
- `oldest`: Unix timestamp of last Tuesday 00:00 (compute from `currentDate`; if today is Tuesday, use last week's Tuesday). Compute it with the shell rather than guessing: `date -j -f "%Y-%m-%d %H:%M:%S" "YYYY-MM-DD 00:00:00" "+%s"` on macOS. **Pass it as a string** (e.g. `"1791237600"`), not a number — the parameter type is string.
- `limit`: 100 (the channel rarely exceeds this between syncs)
- Skim for: customer issues raised, blockers surfaced, decisions made, PR/release announcements — anything that should appear in the status update or as a discussion topic. Skip the previous status thread itself (already fetched in Part 1).
- For any parent message that has replies (`reply_count > 0`) and looks substantive (customer feedback, bug reports, blockers, decisions, anything you might cite), follow up with `slack_read_thread` on that message's `ts` to read the replies. Run these thread fetches in parallel where possible. Resolutions, additional context, and decisions often live in the thread rather than the parent message.

### 2b. Current and upcoming cycle goals (Linear)

**Used for:** primary source for the **forward-looking goals** that annotate each in-progress item in the consolidated status & goals section, and frames which items count as "this cycle" for the status portion.

Cycle goals live in Linear: one `Goals (YY.NN)` document per Speech Recognition cycle, attached to that cycle — `YY` is the two-digit year the cycle starts in and `NN` is the cycle number (e.g. `Goals (26.43)`). Each document holds one `### N. <title>` section per goal, with a short factual paragraph. See `references/linear.md` for the convention.

**Part 1 — locate the cycles.** Call MCP `list_cycles` with `teamId: "SR"` (omit `type` to get all cycles at once); pick the cycle with `isCurrent: true` and the next cycle (the earliest `startsAt` after the current cycle's `endsAt`). Note each cycle's `name`, `number`, `startsAt`, and `endsAt`.

**Part 2 — read the Goals documents.** Call MCP `list_documents` with `query: "Goals ("`, `fields: ["id", "title", "url"]`, and pick the results whose titles are exactly `Goals (YY.NN)` for the current and next cycles — derive `YY` from each cycle's own `startsAt` year and `NN` from its `number` (e.g. startsAt 2026-12-06, number 43 → `Goals (26.43)`). Call MCP `get_document` on each match and extract the goals. If the next cycle's document does not exist yet, the heuristic below falls back to the current cycle's goals. If the current cycle's document is also missing, note it for step 5 — the status section is then composed without goal annotations.

**Pick which cycle's goals are "forward-looking" using this heuristic:**
- Compute `days_elapsed` (today − current cycle `startsAt`) and `days_remaining` (current cycle `endsAt` − today) for the current cycle.
- If `days_remaining > days_elapsed` (today is in the **first half** of the current cycle) → forward-looking goals = **current cycle's** goals. The section header is **`Status & goals — [CURRENT CYCLE NAME], ending [DATE]`**.
- Otherwise (today is in the **second half** of the current cycle) → forward-looking goals = **next cycle's** goals. The section header is **`Status & goals — [CURRENT CYCLE NAME] (goals for next cycle: [NEXT CYCLE NAME], starting [DATE])`**.
- Always surface forward-looking goals — never drop them. If today is in the second half but the next cycle's Goals document does not exist in Linear yet, fall back to the current cycle's still-open goals and label the section **`Status & goals — [CURRENT CYCLE NAME], ending [DATE] (remaining goals)`**.

The cycle name in the **status & goals** section header (step 3) is always the **current cycle**, independent of which cycle's goals are being surfaced as forward-looking.

Echo back to the user: both cycles' names + dates, which cycle was chosen as forward-looking (and why, in one line), and the goals for both cycles.

### 2c. Fetch selected Linear projects and tickets:

**Used for:** primary source of truth for the **status portion** of the consolidated status & goals section — project `get_status_updates` give the authoritative current state, and recent tickets surface concrete progress, blockers, and candidates for **Priority topics**.

Run the following two Linear fetches in parallel:

**Part 1 - Tickets:** Call `list_issues` for the Speech Recognition team, filtered to issues updated in the last 7 days, ordered by `updatedAt` descending, limit 200. Use flat top-level parameters: `team: "Speech Recognition"`, `updatedAt: "-P7D"`, `orderBy: "updatedAt"`, `limit: 200`. Do NOT use a nested `filter` object — the Linear MCP rejects additional properties. Also pass `fields: ["id", "title", "status", "statusType", "project", "url", "updatedAt", "assignee", "completedAt", "priority"]` — this returns everything needed to compose the message (especially each issue's slug `url` for hyperlinks) without dragging issue descriptions into the response, so the result usually returns inline instead of spilling to disk. The result might exceed the token budget and spill to disk. In that case, run the bundled summarizer to get a categorized listing:

```bash
python3 <skill-dir>/scripts/summarize_linear_issues.py <FILE_PATH>
```

Resolve `<skill-dir>` from this skill's installed location (the directory containing this `SKILL.md`).

It groups issues into Recently Completed (last 7 days; override with `--days N`), In Progress, and In Review, with one line per issue (`updatedAt | status | SR-id | title | [project] | url`).

Note any items representing meaningful progress, blockers, or newly completed work for the status update.

**Part 2 - Projects:** Call MCP `list_projects` for the Speech Recognition team with `state: "in_progress"`, plus a second call with no state filter but `updatedAt: "-P14D"` to catch projects recently moved to paused, blocked, or completed. Use flat top-level parameters (same shape as `list_issues`): `team: "Speech Recognition"`, `state: "in_progress"`, `limit: 50`. Deduplicate. For each project returned, call MCP `get_status_updates` with `type: "project"` (required), `project: "P-SR-XXXX"`, `limit: 2` to retrieve the two most recent project updates and read them. Use these updates (not just the project name) as the source of truth for current project status (if it is recent). If a project has no status updates or they are stale (>14 days old), fall back to inferring status from the issue activity fetched in Part 1 — look for issues in that project among recently completed, in-progress, and in-review items. Note: `tool_call` accepts only one tool invocation per call for MCP tools — issue multiple `tool_call` calls in parallel within the same assistant turn.

### 2d. Fetch standup notes (Linear cycle documents)

**Used for:** granular ground truth — adds week-level detail (what shipped, what's still in flight) to the status portion of the consolidated section and surfaces blockers and follow-ups that become **Priority topics** or **Other notes**.

Standup notes live in Linear: one `Stand-ups (YY.NN)` document per Speech Recognition cycle, attached to that cycle — `YY` is the two-digit year the cycle starts in and `NN` is the cycle number (e.g. `Stand-ups (26.42)`). Each document holds one `## <linear-date date="YYYY-MM-DD">` section per standup with a Person/Status table. See `references/linear.md` for the convention and how to create the document for a new cycle.

**Part 1 — locate the documents.** Call MCP `list_cycles` with `teamId: "SR"` (omit `type` to get all cycles at once); pick the cycle with `isCurrent: true` and note its `number` (N) and `startsAt`. The document title is `Stand-ups (YY.NN)`: `YY` is the two-digit year of `startsAt`, `NN` is N (e.g. startsAt 2026-11-22, N=42 → `Stand-ups (26.42)`). Call MCP `list_documents` with `query: "Stand-ups"`, `fields: ["id", "title", "url"]`, and pick the result whose title is exactly `Stand-ups (YY.NN)`. If fewer than 10 days have passed since `startsAt`, the window reaches into the previous cycle — take it from the same `list_cycles` result and derive its title from its own number and start year. If no exact title match exists, fall back to matching by content: `list_documents` with `query: "Stand-ups"`, `orderBy: "updatedAt"`, then `get_document` on the newest candidates and keep the documents whose `<linear-date` headers fall inside the target cycles' date ranges.

**Part 2 — extract the standups.** Call MCP `get_document` for each located document, then run the extractor that ships with this skill. Pass the tool-result file if the harness spilled one, or pipe the `get_document` result through stdin; the script accepts the raw JSON or the document markdown:

```bash
python3 <skill-dir>/scripts/extract_recent_standups.py - --days 10 << 'EOF'
<get_document result or document markdown>
EOF
```

Resolve `<skill-dir>` from this skill's installed location (the directory containing this `SKILL.md`).

It prints one block per standup from the last 10 days (`--days` to override): date header, one `name:` entry per participant with their bullets, plus any notes. It skips future-dated template sections and participants without updates. Names come from the document itself — no ID mapping is needed.

**Part 3 — parse the printed blocks.** Extract:
- Items completed or newly deployed
- Items still in progress and their current state
- Blockers, questions, and follow-up items

---

## Step 3 — Compose the status update

Here you will synthesize the information gathered in Step 2 into a concise status update message for the team Slack channel. Follow the exact structure and formatting rules outlined below to ensure consistency with prior messages.

**Part 1**: Review all the gathered context and identify the most important updates, progress, and discussion topics to include in the message. Use the cycle goals from step 2b as the backbone for the status & goals list — walk every cycle goal and annotate each with its current status from steps 2c–2d. This ensures no active goal is silently dropped due to low Linear activity or missing standup mentions. Think about how items from steps 2c–2d (current status) relate to the forward-looking goals from step 2b — each in-progress item should be paired with its goal where one exists. Prioritize clarity and brevity. Focus on what the team needs to know for the upcoming sync meeting.

**Part 2**: Write the Slack message using this exact structure:

```md
**Preparation for Weekly SpeechRec Sync Meeting - [DD Month]**

<@UBCF2ADNE|Jakob> <@U086V4A6JB0|Dan Engel> <@UC93DK477|Henrik> <@U07HFSS28MR|Kevin> <@U1B9GHW8L|Lars> <@U04G8U5SVJL|Michael> <@U090GQJ004F|James Kane> <@U08EY8UDKS6|Nicklas Frahm>

——————————————————————————

**[STATUS & GOALS HEADER — pick the exact form from step 2b based on cycle position]:**
1. **[Item name](Linear URL)** – [concise current status: what's done, what's in progress, what's blocked]; → [forward-looking goal from step 2b if one applies, else omit]
2. ...

——————————————————————————

**Priority topics for discussion Tuesday:**
1. **[Topic](Linear URL)** – [why it needs discussion / who should weigh in]
2. ...

——————————————————————————

**Other notes:**
1. **[Topic](Linear URL)** – [any additional notes, follow-ups, or reminders for the team]
```

Rules:
- Each item in the status & goals list combines a concise current status (from steps 2c–2d) with the matching forward-looking goal from step 2b, separated by `; →`. The goal after the arrow must be a **full descriptive sentence** (e.g. `→ Match English model with German/French quality and update Symphony whitepaper numbers`), not a numbered reference or shorthand (e.g. do NOT write `→ 1b. Model patch - English`). Rewrite the cycle goal text into a self-contained sentence the reader can understand without cross-referencing the cycle goals list. If an item has no forward-looking goal, omit the arrow and goal portion — just state the status. If a forward-looking goal has no corresponding in-progress item (new initiative not yet started), list it with the goal text alone as a full sentence, prefixed with `→`.
- When a project or item has been completed since the previous weekly update, include it in the status & goals list and append `:done:` after the item's hyperlink, separated by a single whitespace on either side (e.g. `**[Item name](URL)** :done: – [status summary]`). Do not drop completed projects until they have appeared in a weekly update message stating that they are completed — the team needs explicit closure confirmation.
- Keep each status line to 1–2 sentences. Be specific about state: what shipped, what's in flight, what's blocked.
- Discussion topics should be actionable: things that need a decision, alignment, or visibility — not general FYIs.
- Each enumerated list item's bold name should itself be a hyperlink to the relevant Linear project or ticket when one exists. Use the format `**[Item name](URL)**`. Only omit the link if no directly relevant Linear URL is available.
- When referencing a Linear ticket inline within a status description (e.g. `SR-3341`, `SR-3090`), always embed it as a markdown hyperlink to the ticket URL — e.g. `[SR-3341](https://linear.app/corti/issue/SR-3341/...)`. Construct the URL from the ticket's `url` field in the `list_issues` results (the full slug URL, not just the bare ID). Never leave a bare `SR-XXXX` reference without a link.

Message formatting:
- The @mention format uses `<@USERID|name>` — preserve the user IDs from the previous message.
- Use `**double asterisks**` for ALL bold text — section headers, item names within lists, and topic names. Single asterisks render as italic via `slack_send_message` and must not be used for bold.
- Use numbered lists for items and topics, not bullet points.
- Use markdown links (e.g. `[text](url)`) for any references to Linear projects, tickets, or other resources.
- Use ticks `` for any inline code references (e.g. tool names, service names, endpoints, specific commands, language codes, or data source identifiers).
- Add a `——————————————————————————` line (em-dashes) between each major section (after the preamble, after the status & goals list, after the topics list).

---

## Step 4 — Send the update

Once the message is composed, send it to the user as a Slack DM.

1. The Slack MCP tool descriptions already expose the authenticated user's Slack ID (e.g. `slack_search_public_and_private` and `slack_send_message` state it as "Current logged in user's user_id is …"). Use that ID directly — no profile lookup is needed.
2. Send the message with `slack_send_message`, using that Slack user ID as the `channel_id` (Slack treats a user ID as a DM channel). A complete pre-read exceeds the 5000-char per-message limit — split it into chunks per `references/slack.md`, which also documents how to convert a paste-ready single-message version if the user prefers to post it themselves.
3. After sending, echo the returned message link back to the user in the conversation.

## Step 5 — Follow up

Report any issues encountered during the process of executing this skill (e.g. missing context, fetch errors).

## Reference Files

- `references/slack.md` — Slack channel IDs, status-message recipient mentions, and how to send the weekly message (5000-char limit, threaded chunks, paste-ready fallback)
- `references/linear.md` — where cycle goals and standup notes live: cycle-document conventions, discovery queries, and the standup table format
