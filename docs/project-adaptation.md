# Adapt a generated project

Template initialization applies mechanical, allowlisted identity and template
file changes. It does not infer a product, stack, architecture, or deployment
plan. `.template/metadata.json` with `initialized: true` records that mechanical
step only; it is not evidence that project guidance has been adapted.

After hosted or local initialization, and when a material stack, architecture,
or workflow change affects project guidance, review the actual project and adapt
the affected instructions before calling setup complete. For an already
initialized project, preserve valid project decisions and correct only remaining
template defaults or stale facts.

When selecting a stack, follow [stack choices](stacks.md) before scaffolding.
For a JS/TS app with shared data, navigation, or complex controls, use the
[TanStack guide](tanstack.md) to identify the smallest useful addition.
Keep only the applicable guidance in the generated project. A static page,
a bare foundation, or an unrelated service can skip this evaluation.

For UI projects, retain and tailor applicable design references, preserve actual
design context, and adapt the [design route](design.md) to the project. For an
established non-UI project, remove the root design route, unused design docs, and
unused design-tool configuration. Update remaining callers, including links in `docs/stacks.md`. Decide from the
project's scope, not the current task: backend work in a web app still retains
its design guidance. Keep potentially applicable guidance while scope is undecided.

During new UI project setup, follow [Design setup](design/setup.md) to install or
reuse the applicable upstream guidance. Retain short triggers, sources/selectors,
and availability fallbacks in the generated `AGENTS.md`. For compatible React
apps adopting Fluid, configure its registry and selected components in the actual
app; do not add an app scaffold or a custom registry to the neutral foundation.
Retain applicable skill triggers from design setup, but preserve full upstream
packages and invocation metadata unchanged. Do not add automatic-invocation
overrides or change global copies. The [skill index](skills.md) distinguishes
bundled packages from optional external providers; [maintenance](skills-maintenance.md)
owns reviewed whole-package updates and pruning.
Preserve the environment routes for ChatGPT, local Codex, and Codex Cloud, using
capabilities rather than machine-specific paths or assumed tools.
Verify portable skill resources, runtime access, and actual checks separately;
a global installation is not Cloud setup. UI/UX Pro Max and editable design
tools are optional, and existing invocation restrictions remain in force.

Rewrite the generated root `AGENTS.md` for the project rather than appending
an application section to untouched template guidance. Preserve applicable
secrets, validation, and authority rules. Retain [issue](issues.md), [Git workflow](git-workflow.md),
and [skill-discovery](skills.md) routes, or equivalent scoped guidance preserving
skill selection, coherent commits, validated delivery (including local `main`),
and cleanup. Adaptation must not weaken these policies or safeguards.
Remove template creation, local-project creation, and foundation-maintenance
routes from the generated root. Tailor `README.md`, relevant architecture and
setup docs, `CONTRIBUTING.md`, and `SECURITY.md` to actual usage and reporting
routes. Document the chosen stack, runtime and deployment boundaries, supported
mise commands/checks, and durable skill triggers with their source and fallback
only when those choices are established.

If the request is only for a bare foundation or product choices are unresolved,
record that boundary and leave the stack and deployment undecided. Do not invent
commands, tests, services, release steps, or dependencies. Add real application
checks to `mise run ci` only when the project has checks that apply. Before
removing template files or docs, check their references and the checks/tasks
that use them, then update affected docs and validation together.

Before setup is complete, perform the [new-project freshness gate](dependency-freshness.md#required-new-project-freshness-gate)
and record the project's hook strategy. Inspect existing Git hook ownership and
host support; choose either reviewed project-local hooks or explicit manual
checks, and explain that choice. Do not silently install hooks, alter global
Git configuration, bypass host trust, or imply hooks replace CI. Keep applicable
lint/format checks required either way; follow [tooling guidance](tooling-pilot.md)
and the [design hook workflow](design/workflow.md#enable-applicable-automatic-checks)
when relevant.

Run the checks supported by the actual project after adaptation. An explicitly
requested bare foundation can be complete with the stack and deployment
undecided. Report missing required project facts or unavailable required checks
instead of claiming completion.

Adapt the [machine-readable map](agent-map.md) and [stack specialists](skills.md#invocation-and-portability) with `project:adapt` after
initialization, using the established whole-project scope. Preserve its link from
root AGENTS.md. That mechanical step does not personalize the stack or guidance.
The inherited numbered work records are marked template history; do not treat
them as open project work or publish them as new project issues.

## Check adaptation and hook ownership

Prerequisites: initialized generated checkout, reviewed configuration and the
established whole-project scope. Use the canonical preview/apply recipe in
[map adaptation](agent-map.md), then inspect the changes:

```sh
git status --short -- .agents/
git diff -- AGENTS.md docs/agent-map.json docs/skills.md docs/stacks.md
mise run lint
# Read-only hook ownership inspection; run at the generated repository root.
git config --show-origin --get core.hooksPath
git rev-parse --git-path hooks
```

`lint` must exit `0`, including offline map/integrity and task validation. Nonzero
requires fixing the reported paths/anchors/tasks or project checks; do not delete
validation to silence it. The diff must retain environment/skill/delivery routes,
risk-based routine auto-merge (including the bounded workflow-guidance exception)
and specific high-risk current-head approval,
remove template routes, and retain UI/motion for backend work within a UI app. After permitted design-doc removal,
rerun lint. Commands cannot prove the rewritten guidance fits the real product;
inspect its stack, boundaries, source facts and remaining callers manually.

`core.hooksPath` inspection exits `1` when unset; that is normal, not evidence of
no hooks. Inspect the directory reported by `rev-parse` and any configured path
with the available filesystem tool before choosing manual checks or owned hooks.
Record owner, enabled executable hooks and the chosen strategy in bootstrap
completion evidence. Installing hooks is a separate reviewed project-local change;
never run a hook installer solely to inspect readiness.
