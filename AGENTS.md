# Working in this repository

Use repository mise tasks and preserve unrelated edits. Carry authorized work
through relevant validation; report results and limitations.

Confirm repository, branch/revision, and scope. Read relevant README sections
and instructions for paths you touch. For unfamiliar projects or cross-thread
continuity, select `context` for relevant [context guidance](docs/context.md).
Do not load unrelated history or audit the repository for routine changes.

Inspect actual tools and permissions in ChatGPT, local Codex, or Codex Cloud;
follow [Environment routes](docs/environments.md#choose-tools-by-capability).
Use direct tools when sufficient. Do not start another execution task solely to
read files or perform supported GitHub operations.
For repository search, select compatible tools using
[search guidance](docs/environments.md#repository-search); optional accelerators
are never required.

- Keep secrets and real secret references out of commits, logs, and chat.
- Select applicable skills automatically from the task and project stack.
  Use one provider per name. Prefer the active provider, then consult the
  [reviewed catalog](docs/skills.md) for gaps. Never prompt for skill names.
  Preserve disablement and explicit-selection rules. During setup or for a
  concrete capability gap, follow [Skill discovery](docs/skills.md) and record
  durable routes; do not load skills just to satisfy a process step.
- For local website inspection, screenshots, and visual iteration, prefer
  Agent Browser, with the [reviewed source](.agents/skill-catalog/agent-browser/SKILL.md) as fallback.
  For WebMCP, load `agent-browser skills get webmcp-gen` and follow
  [website verification](docs/design/verification.md).
  For reusable web motion, prefer the available Animation Playground skill.
  See its [fallback guide](.agents/skill-catalog/animation-playground/SKILL.md)
  to search the plugin and retrieve source. Use its JSON fallback if needed.
- For new projects, follow [New project recipe](docs/new-project.md) or
  [Local setup](docs/local-projects.md), then [Project adaptation](docs/project-adaptation.md).
  Tailor UI guidance or remove it for established non-UI projects. Update affected
  guidance and checks when the stack, architecture, or workflow changes.
- Use or reuse an issue unless a trivial, self-contained PR can track the work.
  Use tracked Markdown offline. See [issue tracking](docs/issues.md#choose-a-tracker).
- Keep one writer per branch. Commit reviewed changes frequently. Save the first
  useful change early to an authorized recovery destination, then useful increments
  and before long operations or handoffs. Use a private task branch or private
  artifact store for unpublished work; push reviewed public work only within scope.
  Verify [recovery](docs/git-workflow.md#verified-recovery-checkpoints).
  For cloud or extended work aim for at most 15–30 minutes of unpushed progress.
  Unfinished checkpoints are OK. Save before full CI.
- Open one focused PR when ready. Use a draft for early collaboration or checks.
  Stack layers target their parent, other PRs target `main`. Follow the
  [delivery policy](docs/git-workflow.md#standing-delivery-policy).
- Run affected checks. Use `mise run ci` for setup, task, or validation changes;
  use `mise run security` for workflow or security changes.

Select matching task routes from [the machine-readable agent map](docs/agent-map.json).
Read entries in order: entries without `when` are required for a matching route;
read conditional entries only when their stated condition applies. Cross-route
references follow the same rule. Select all relevant routes, including `motion`
for every motion task. Do not load every linked document by default.
The map is navigation, not permission or native skill activation; linked guidance
remains canonical. See [map format and adaptation](docs/agent-map.md).

## Local-first checks and merge review

The executor runs applicable mise checks; Muse covers execution or coverage gaps.
Follow [executor-owned validation](docs/environments.md#executor-owned-validation)
for exact-revision evidence and passed/failed/skipped/unavailable/intentionally
inapplicable reports. Local CI PASS alone is not security clearance or merge eligibility.
The executor classifies PR risk and verifies current-head checks, reviews and
protection under the [risk-based merge policy](docs/git-workflow.md#risk-based-merge-policy).
Eligible routine PRs should auto-merge after their gates pass, without a fresh
approval request. High-risk changes still need independent review and specific
user approval; bounded owner-authorized workflow guidance can qualify for
moderate risk under that policy. KETA is an optional reviewer, not a mandatory merge gate.
