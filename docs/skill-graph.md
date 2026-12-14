# Skill dependency graph

Every skill's dependencies, rendered from each plugin's `plugin.json`
`dependencies` map by [`bin/skill-graph`](../bin/skill-graph).

Regenerate with `bin/skill-graph --markdown --out docs/skill-graph.md`.

```mermaid
%%{init: {'flowchart': {'curve': 'step'}}}%%
flowchart LR

subgraph coding["coding (vendored from github.com/Jeffallan/claude-skills)"]
  api-designer
  delete-comments
  find-skills
  frontend-design
  incident-trace
  latex
  linear-ticket
  mermaid-diagrams
  open-pr
  resolve-merge-conflicts
  review-pr-comments
  skill-creator
  synapse-mcp
  technical-writing
end

subgraph grafana["grafana (vendored from github.com/grafana/skills)"]
  alerting-irm
  alloy
  app-observability
  beyla
  dashboarding
  grafana-oss
  loki
  loki-label-analyzer
  mimir
  opentelemetry
  performance-rca
  profilecli-insights
  prometheus
  prometheus-cardinality-troubleshooter
  prometheus-label-strategy
  promql
  pyroscope
  tempo
end

subgraph learning["learning (vendored from github.com/janestreet/agent_skills)"]
  socratic-tutor
end

subgraph obsidian["obsidian (vendored from github.com/obsidianmd/obsidian-skills)"]
  obsidian-markdown
end

subgraph pm["pm (native)"]
  obsidian-notes
  prioritize-tasks
  speechrec-cycle-goals
  speechrec-weekly-update
  standup-summary
end

subgraph pocock["pocock (vendored from github.com/mattpocock/skills)"]
  code-review
  codebase-design
  diagnosing-bugs
  domain-modeling
  grill-me
  grill-with-docs
  grilling
  handoff
  implement
  improve-codebase-architecture
  pr
  prototype
  research
  tdd
  to-spec
  to-tickets
end

  adaptive-metrics
  dpm-finder

  find-skills --> skill-creator
  grill-me --> grilling
  grill-with-docs --> domain-modeling
  grill-with-docs --> grilling
  implement --> code-review
  implement --> tdd
  improve-codebase-architecture --> codebase-design
  improve-codebase-architecture --> domain-modeling
  improve-codebase-architecture --> grilling
  incident-trace --> synapse-mcp
  obsidian-notes --> obsidian-markdown
  performance-rca --> profilecli-insights
  performance-rca --> pyroscope
  prioritize-tasks --> linear-ticket
  prioritize-tasks --> obsidian-notes
  prometheus-cardinality-troubleshooter -.-> adaptive-metrics
  prometheus-cardinality-troubleshooter --> alloy
  prometheus-cardinality-troubleshooter -.-> dpm-finder
  prometheus-cardinality-troubleshooter --> loki-label-analyzer
  prometheus-cardinality-troubleshooter --> prometheus-label-strategy
  prometheus-cardinality-troubleshooter --> promql
  prometheus-label-strategy -.-> adaptive-metrics
  prometheus-label-strategy --> alloy
  prometheus-label-strategy -.-> dpm-finder
  prometheus-label-strategy --> prometheus-cardinality-troubleshooter
  prometheus-label-strategy --> promql
  standup-summary --> obsidian-notes
  tdd --> code-review
  tdd --> codebase-design

classDef external stroke-dasharray: 4 4, fill:#f9f9f9
class adaptive-metrics,dpm-finder external
```
