# Design and UI work

Preserve the product's identity and established controls unless a redesign is
requested. For new work, start with real content and the user's main action.

## Visual decisions

- Choose a layout that earns its space. Lead an editorial page with the story,
  a search tool with results, and a tracking app with the next action. Use cards
  when grouping helps comparison. Remove repeated wrappers and competing headings.
- Pick type for the writing, data density, language and platform. Test actual
  headlines, long labels and numbers at phone width. A system stack is a good
  starting point for utilities. Use a distinctive face where it carries the brand.
- Give the primary action a solid fill and secondary actions a clear outline
  by default. Prefer a text action for low emphasis. Avoid washed-out tints.
  Verify actual rendered styles, contrast, focus, pressed, loading and disabled
  states. Keep status and selection understandable without color alone.
- Use a deliberate accent and a readable neutral scale. Check light and dark
  appearances when supported. Use motion to explain feedback or continuity.
  Repeated actions should respond immediately.

Before expanding a design, cover the name and logo. Can someone tell what the
product does and what to do next from the first screen? If the same layout
and copy could sell three unrelated products, [revise the composition](design/workflow.md#review-the-rendered-design).

## How to work

Follow the [design workflow](design/workflow.md) for every UI task. Review the
requested screen/flow inventory first, prove a representative normal and ordinary
expanded state before propagating substantial changes, then verify the affected
scope. Small refinements use the short path. An audit-only request produces
findings; a request to implement improvements continues through scoped fixes and
confirmation without a new routine approval round.

Use the product brief and rendered UI to judge the design. Apply Fluid guidance
for adopted Fluid controls, Modern Web Guidance for unresolved browser questions and
React Best Practices for relevant performance decisions. Load only what fits.
For a concrete gap in UI hierarchy, spacing, typography, control affordances,
feedback, or accessibility, optionally consult the project-local
[TypeUI Fundamentals skill](../.agents/skill-catalog/typeui-fundamentals/SKILL.md).
Load the existing design system first, then only the relevant TypeUI reference;
it does not choose project tokens, replace primitives, or perform an additional
whole-app audit. See [resource routing](design/resources.md).
For any animation or motion work, always load and apply the relevant
[Emil guidance](design/emil-skills.md), including work within Fluid. Preserve
Fluid's adopted tokens and components; resolve conflicts explicitly.

At the start of applicable web-facing UI work, check whether the Annotations
Extensibility skill/plugin is available to the agent and inspect the intended
browser's host capabilities alongside WebMCP. Invoke the skill only when
explicitly selected or permitted by its native invocation policy. Otherwise,
consult the [official guidance](https://learn.chatgpt.com/docs/annotations-extensibility)
and, when project/task instructions authorize it, read the available skill source
as manual guidance; follow [Skill discovery](skills.md). Choose only concrete
feedback hooks (targets, context, or reversible previews) and useful structured
actions before implementation. Feature-detect APIs and verify behavior in the
actual host. If guidance or a capability is unavailable, continue with ordinary
UI and record the fallback and host-evidence gap. See the
[early capability check](design/verification.md#early-capability-check).

During new web-project setup, follow [Design setup](design/setup.md).
Prefer native controls for simple needs. For richer React interactions, consider
Base UI directly or selected Fluid components when their behavior fits. Keep
the project's visual identity and avoid a second primitive library for the same
control. For new screens or substantial visual or layout changes,
use the MagicPath plugin early by default under the
[design workflow](design/workflow.md#use-magicpath-early). Figma, generated
references, and UI/UX Pro Max remain available when useful.

| Task | Guidance |
| --- | --- |
| First UI setup, runtime readiness, or Cloud portability | [Design setup](design/setup.md) |
| Fluid components, registry setup, custom motion, or measured interaction review | [Fluid Functionalism](design/fluid.md): required for adopted Fluid UI work; use the unchanged bundled skill under the [invocation policy](design/fluid.md#project-local-automatic-invocation) |
| Scenario entry points, product/design context, representative screens, external-design handoffs, critique, or hooks | [Workflow](design/workflow.md) |
| Optional exploration of an unsettled direction | [UI/UX Pro Max](design/ui-ux-pro-max.md) |
| Unsettled or material stack choices | [Stack selection and approval](stacks.md#add-the-stack-the-project-needs) |
| UI icon selection and use | [UI icon policy](design/resources.md#ui-icons) |
| Skill responsibilities, component choices, or overlapping guidance | [Resource routing](design/resources.md) |
| Local website inspection, screenshots, visual iteration, accessibility, or host integrations | [Verification](design/verification.md) |
| Native invocation, availability, or manual-guidance fallback | [Skill discovery](skills.md) |
