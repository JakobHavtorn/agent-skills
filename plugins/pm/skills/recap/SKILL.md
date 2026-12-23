---
name: recap
description: >-
  Recap the current conversation for a user who returns after a gap and has
  forgotten the details. Re-checks the live state of every PR, CI run, ticket,
  Slack thread, branch and worktree the thread touched, then writes a
  self-contained summary: goal, done-or-not verdict, artifact status, decisions,
  open questions, next steps and cleanup. This skill should be used when the
  user comes back to a thread and asks "are we done here?", "where were we?",
  "what did we do here?", "where did we leave that?", "status?", "merged?",
  "what is our PR?", "did you push everything?", "which follow-ups are still
  open?", "catch me up", or "remind yourself about the X work we did earlier".
  Also use it when the user reports an outside change ("116 merged"), asks to
  relist earlier points "without assuming I remember", or wants a summary
  "absolute, not relative to our turns". Not for standups or time-window
  reports (standup-summary) or documents for another agent (handoff).
---

# Recap

Rebuild the user's context for this thread. The user forgot what happened, and the world moved on since the last turn. Check the world first, then summarize.

## Defaults

| Parameter | Default | Override |
|---|---|---|
| Scope | The whole current conversation, including compaction summaries | The user names a topic ("the admin privileges work"): recap only that topic |
| Live check | Every artifact named in the thread | The user says "don't check, just summarize" |
| Length | One screen (about 40 lines) | The user asks for detail |
| Output | Chat reply | The user asks for a file or a note; see Step 6 |
| Time format | Absolute dates and times (`2026-12-03 14:05 CET`) | None |

## Step 1: Detect the available tools

Run these checks in one batch. Each result decides which method Step 3 uses.

| Check | Command or test | If unavailable |
|---|---|---|
| Git repo | `git rev-parse --show-toplevel` | Skip branch and worktree checks |
| GitHub CLI | `gh auth status` | Use the Linear MCP PR tools if present; else mark PRs "not checked" |
| Linear | A Linear MCP tool is in the tool list | Mark tickets "not checked" |
| Slack | A Slack MCP tool is in the tool list | Mark threads "not checked" |
| Other trackers | MCP tools for incident.io, Notion, Grafana and similar | Mark those artifacts "not checked" |

Exit gate: you know which artifact types you can check live.

## Step 2: Harvest the thread

Read the conversation from the start. Include compaction summaries and fork headers. Extract:

1. **Goal**: the outcome the user wanted, in one sentence. If the goal changed during the thread, use the latest goal and note the change.
2. **Artifacts**: every PR, CI run, ticket, Slack thread, branch, worktree, commit, file, document and dashboard. For each, record the **last known state** in the thread and the time of that turn.
3. **Decisions**: each choice the thread settled, with its reason. Include rejected options when the reason matters.
4. **Open questions**: unanswered questions, and who must answer each one (user, reviewer, other team).
5. **Planned next steps**: steps that the thread agreed on but did not complete.
6. **Gap**: the time between the last turn and now.

Exit gate: each artifact has an identifier you can query (URL, number, ID or path).

## Step 3: Refresh the live state

Query every artifact in parallel. Use the method that Step 1 detected.

| Artifact | Preferred method | Fallback |
|---|---|---|
| PR | `gh pr view <url> --json state,mergedAt,isDraft,reviewDecision,statusCheckRollup,comments,reviews` | Linear MCP pull-request tools |
| CI run | `gh run view <id> --json status,conclusion` | Check rollup of the PR |
| Ticket | Linear MCP: retrieve the issue (status, assignee, comments since the gap) | Issue tracker CLI or API |
| Slack thread | Slack MCP: read the thread; keep replies after the last turn | Mark "not checked" |
| Branch | `git fetch -q`, then `git status -sb` and `git log @{u}..` (unpushed) and `git log ..@{u}` (behind) | None |
| Worktree | `git worktree list`; `git -C <path> status --porcelain` for uncommitted changes | None |
| Deploy or rollout | The repo's deploy tooling, or the PR that releases it | Mark "not checked" |

Rules:

- Never guess a state. If a query fails, write "not checked" and the reason.
- Trust a user statement about an outside change ("116 merged"), but confirm it when you can.
- In a forked session, expect other forks to have acted. Live state wins over thread history.

Exit gate: each artifact has a live state or a "not checked" reason.

## Step 4: Compare and decide the verdict

For each artifact, compare the last known state with the live state. Mark each change: merged, closed, new review comments, CI failed, new Slack replies, ticket moved, new commits.

Decide the verdict:

| Verdict | Condition |
|---|---|
| **Done** | The goal is met. All PRs merged or closed on purpose, all tickets done, no open questions block the goal. Cleanup items can remain. |
| **Blocked** | The next step waits on someone else: review, answer, deploy window. Name who and what. |
| **Not done** | Work remains that the agent or the user can do now. |

Exit gate: one verdict with a one-line reason.

## Step 5: Write the recap

Write for a reader who remembers nothing about the thread.

- **Answer first.** If the user asked a narrow question ("Merged?", "What is our PR?"), the first line answers it. The recap follows.
- **Self-contained.** Never refer to earlier turns: no "option 2", "the bullets above", "as discussed". Restate the content.
- **Absolute.** Use full dates, full URLs and full identifiers. Write "2026-12-03", not "yesterday".
- **Short.** Keep it to one screen. Drop empty sections. Use fragments.

Use this template:

```markdown
<one-line answer to the user's question, if they asked one>

**Goal:** <one sentence>
**Verdict:** <Done | Blocked | Not done>: <reason>. Last activity <date time>; gap <N hours or days>.

**Changed since <date time>**
- <artifact>: <old state> → <new state>

**Artifacts**
| Item | Status | Note |
|---|---|---|
| [<repo>#<n>](<url>) | <merged / open, approved / open, CI failing / not checked> | <one fragment> |

**Decisions**
1. <decision>: <reason>

**Open questions**
1. <question>: waiting on <who>

**Next steps**
1. <step>: <owner: you / agent / name>

**Cleanup**
- <worktree, branch or temp file to remove>
```

Exit gate: the recap fits on one screen and contains no relative references.

## Step 6: Offer the follow-up

End with one question that offers the most useful next action. Pick one:

- Verdict **Not done**: offer to do the first next step.
- Verdict **Blocked**: offer to draft the nudge or set a reminder.
- Verdict **Done**: offer the cleanup. Name each worktree and branch. Do not remove anything without the user's go-ahead.

Persist the recap only when the user asks. If the `obsidian-notes` skill is available, append it to today's daily note through that skill. Otherwise write it to a file the user names.

## Edge cases

- **No artifacts** (a discussion thread): skip Steps 1 and 3. Recap the goal, conclusions, decisions and open questions.
- **Very long thread**: harvest from the compaction summaries plus the turns after the last compaction. Say which parts came from summaries.
- **Goal drift**: if the thread covered several goals, list each with its own verdict. Keep the latest goal first.
- **Artifact from another repo**: query it by full URL; do not assume the current repo.
- **Rate limits or auth failures**: report "not checked: <reason>" and continue. Do not stop the recap.
