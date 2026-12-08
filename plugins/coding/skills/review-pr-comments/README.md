# review-pr-comments

Address PR review comments by fetching unresolved review threads via `gh api`, assessing which warrant code changes, implementing those changes, and running the linter. Does not commit or push.

## What it does

Fetches unresolved review threads on a PR via GitHub's GraphQL API and review-level comments via the REST API, presents an assessment of each thread to the user, and implements code changes for threads that warrant them. Runs the linter after changes but does not commit or push.

## Triggers

- "address PR review comments", "fix review comments"
- "respond to PR feedback"
- "handle review comments", "handle PR feedback"
- "address review feedback", "resolve review comments"
- "process review comments", "review comments"

## Prerequisites

- `gh` CLI authenticated
- Git repository with an open PR

## Platform

Works on **CLI-based agents** (Claude Code, OpenCode, etc.).

## Setup

```bash
# Choose dev-workflow when prompted.
npx plugins add JakobHavtorn/agent-skills

# Or install just this skill
npx skills add JakobHavtorn/agent-skills --skill review-pr-comments
```

See the [main README](../../../../README.md) for more installation options.
