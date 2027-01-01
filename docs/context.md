# Project context and thread continuity

## Start small

Start from the user's task, root instructions, relevant README sections, and the
actual repository/revision. Use the [agent map](agent-map.json) for matching task
routes, not as a request to read every linked document. Inspect the relevant
entry points and expand only when a dependency, uncertainty, or risk requires it.
An unrelated new task does not need old handoffs, every issue, or a full audit.

Codex discovers an instruction chain at session startup; a link in `AGENTS.md`
does not preload its target. Check applicable nested instructions before editing
their paths, including directories below the starting working directory. Do not
assume an active session has reloaded changed instructions: explicitly reread the
changed guidance or start a fresh session. Inspect the installed client's behavior
when discovery differs; a repository convention is not a Codex configuration flag.

Use the smallest reliable source for the question:

| Question | Source |
| --- | --- |
| What is this project and where does this change belong? | Relevant README overview, entry points, then the actual code |
| What rules apply? | Applicable `AGENTS.md` files and the task's canonical guides |
| Why was this choice made? | Relevant decision/architecture record or linked issue discussion |
| What should unfinished work do next? | The owning issue/PR checkpoint or local work item |
| What is true now? | Current checkout, diff, branch/head, checks, and available tools |

Repository-required rules must travel with the repository. Personal preferences
may remain global, but a clone must not require private chat history or a personal
skills folder to understand its obligations. Optional Codex memories are local,
separate from ChatGPT memory, and supplemental; do not rely on immediate capture
or sharing across WSL, Windows, Cloud, or other machines. Do not enable memory or
change global configuration as part of template adaptation.

## Resume existing work

Use the supplied issue, PR, branch, or checkpoint first. When none is supplied,
search the existing tracker narrowly for the requested task before creating new
work. A failed lookup is not an empty tracker. An existing thread can preserve
useful discussion, but even a resumed thread must reconcile live state.

Read the latest relevant checkpoint and only discussions needed to recover intent,
decisions, constraints, and unresolved questions. Confirm the actual repository,
owning branch, full head SHA, diff/base, and check evidence. With a checkout,
follow [branch selection](git-workflow.md#branches-and-stacked-prs) to reconcile
local work with the published revision. A connector cannot establish unseen
local state. Never reset or overwrite work to match an old checkpoint.

If state differs, inspect the intervening changes and update the next action.
Separate observed facts from proposals and unknowns. Reuse exact-revision evidence
only under [executor-owned validation](environments.md#executor-owned-validation).
A previously green report, remembered approval, or old plan does not establish
current merge authority; retain [the Git workflow](git-workflow.md).
Do not start a competing writer when another thread owns the work.

## Record a handoff

At a meaningful pause, transfer, or blocker, put one concise checkpoint in the
owning issue/PR. For local-only or offline work, use the existing
[work item](work/README.md); publish/link it when GitHub becomes available under
[the issue workflow](issues.md). Prefer updating the task's current checkpoint
with the available tools; otherwise add a clearly dated replacement that identifies
what it supersedes. Preserve other authors' content and useful decision history.
Link one authoritative checkpoint rather than maintaining independent copies.

Use the fields that matter; omit empty sections and routine command transcripts:

```text
Updated: date and timezone; checkpoint being superseded, when applicable
Task: owning issue/work item and PR; current owner or thread when known
Intent: goal, acceptance criteria, and explicit non-goals
Decisions: accepted choices and rationale; rejected options worth not repeating
Constraints: user requirements, safeguards, and decisions that still need approval
Completed: useful results and durable references, not a copied file inventory
Open: unresolved questions, blockers, and unverified assumptions
Next: the first concrete action, plus remaining milestones only when useful
Snapshot: repository, branch, base SHA, local HEAD and published SHA or unpushed status
Local work: owning worktree, staged or unstaged paths, untracked work or unknown state
Validation: command/result, exact tested revision, evidence, and missing coverage
References: relevant docs, discussions, designs, and artifacts
```

For Codex, preserve intent and decisions that cannot be recovered cheaply; point
to inspectable implementation rather than duplicating it. For a new ChatGPT chat
without a checkout, include enough explanation and accessible references to make
the handoff self-contained, and state access gaps. Neither handoff is live state.
Keep credentials and private secret references out of it.

Separate concurrent tasks by their existing issue/PR/work-item ownership, not a
single shared `CURRENT_STATE.md`. Do not create a handoff file for every trivial
change or turn a completed task into a permanent startup read. After delivery,
record the actual result in the tracker and retain only reusable project knowledge
in canonical docs. Handoff writing does not authorize merge, deployment, or new work.

## Maintain durable project facts

During [project adaptation](project-adaptation.md), give the root instructions a
short project orientation and pointers, and make the README overview describe the
actual product, stack boundaries, important entry points, and supported commands.
Replace inherited template facts; mark unresolved product or deployment choices
as undecided rather than guessing. Mechanical initialization is not this review.

Keep architectural constraints and non-obvious decisions in the smallest useful
existing document. Add a dedicated architecture or decision record only when it
has real content; link it from the relevant route. Preserve the reason, alternatives
when useful, and the source issue/PR. Avoid a second catalogue of facts that are
obvious from manifests or code. Use nested `AGENTS.md` only for genuinely different
scoped instructions, not identical copies in every directory.

When authorized work changes these facts, update the affected guidance in the
same scoped change. Remove or supersede stale guidance, check links/routes, and
validate against the actual code. Task progress stays in the tracker; global
preferences stay outside repository-managed configuration. Do not run a full
repository documentation refresh after every small edit.

## Sources and discovery checks

Reviewed against official documentation on October 20, 2026:
[AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[Codex memories](https://learn.chatgpt.com/docs/customization/memories?surface=app),
and [lean instructions and progressive disclosure](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
Client behavior can change; verify the actual installed version before changing
configuration. For discovery problems, inspect the starting working directory,
applicable override files, and configured instruction-size limits before adding
more documentation or increasing the budget. This guide sets no client flags.
