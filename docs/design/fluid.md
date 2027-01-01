# Fluid Functionalism in an application

Use the complete [Fluid skill](../skills.md#bundled-selectors-and-entry-points)
and the references it selects. It owns stack inspection, registry composition,
custom motion, and measured interaction review. This document adds only project
choices and boundaries; it does not replace or rewrite that workflow.

## Project-local automatic invocation

The full skill is already bundled. Preserve upstream metadata and files exactly;
no local invocation override or installer is required. Use `$fluid-functionalism`
for a matching task, or the authorized [manual-reading fallback](../skills.md).
Apply it to the components that use Fluid. Discovery does not guarantee selection or runtime access.

## Inspect before changing the app

Use the skill's stack reader against the actual application directory, not
necessarily the monorepo root. Its documented manual check is the fallback when
Node is unavailable. Inspect current source/dependencies rather than retaining
cached stack facts or treating the template itself as a configured React app.

Preserve established component systems and primitive flavors. For a new
React project choosing Fluid, prefer its Base UI flavor. Select
registry items such as `@fluid/base/button`, not invented suffixes. Existing Radix
projects keep their flavor. Do not migrate an incompatible stack or upgrade its
frameworks merely to use the skill. Follow [stack authority](../stacks.md).

## Register, preview, and install selectively

Follow the full skill's current registry recipe after the real app scaffold is
approved. Inspect selected and transitive files/dependencies before applying them.
Preserve customizations; no blanket overwrite, duplicate registry, or full demo-app
clone. Read matching component/craft references rather than guessing from names.

Fluid is a shadcn registry. Use shadcn tooling to inspect and install its items;
compatible stock or other registry items can fill concrete gaps without replacing
adopted Fluid components. Different registry namespaces can still write the same
application paths, so inspect output paths and transitive items before applying.
See [shadcn namespaces](https://ui.shadcn.com/docs/registry/namespace).

The installed component source and matching registry documentation govern its API
and built-in behavior. A Fluid `Button` or `Card` can differ from the stock shadcn
component with the same name. Apply generic shadcn guidance only where it matches
the installed implementation; preserve accessibility and established semantics.

Preserve the project's dependency owner and lockfile. An `npx` command runner does
not authorize a competing package manager or lockfile. Verify the selected CLI's
behavior; use supported previews or reviewed source with established tooling when
necessary. No dummy `components.json` or app dependencies belong in this foundation.

## Keep one visual and interaction system

Follow the [visual decisions](../design.md#visual-decisions) and verify loaded
fonts and optical sizing. Choose buttons by appearance. Fluid's bordered
tertiary variant can serve as the outlined secondary action.
Reuse the existing matching motion provider and test reduced motion. Do not add
duplicate Motion packages/providers or independently retime adopted components.
Use relevant [Emil guidance](emil-skills.md) without competing token systems.
Compact density does not excuse insufficient touch targets or unreadable controls.

Follow the [UI icon policy](resources.md#ui-icons). Check each rendered slot
for fallback glyphs before adding an adapter or another dependency.

## Measure without inventing findings

Follow the bundled audit reference and scripts for their actual arguments,
prerequisites, and measurement contract. Keep tool dependencies/caches outside
the pristine skill directory and production runtime unless the app needs them.
Use safe development data: audits can exercise controls. A different installed
browser tool does not prove the Fluid audit ran.

Combine measurements with [platform-appropriate verification](verification.md):
keyboard/focus, touch, reduced motion, state feedback, and overflow. Timings and
sizes are evidence, not automatic defects; honor intentional accessible choices.
Keep transient results in the task/PR and durable decisions in project records.
Copied application components need deliberate updates against local changes;
updating the skill does not automatically update application source.

The [source manifest](../../.agents/skill-sources.json) records the exact bundled
revision. Its copy is not a pin on the live component registry. Review selected
registry output and installed versions before changing an application.
