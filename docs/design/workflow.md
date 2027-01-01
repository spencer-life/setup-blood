# Design context and focused iteration

Use [the design router](../design.md) to select relevant work. Follow
[skill discovery](../skills.md) for invocation and fallbacks. Read only the
references that apply to the current decision.

## Start from the requested outcome

Choose the starting point from the requested outcome and scope. These are example
requests, not required commands or extra stages:

| Situation | Example request | Agent's starting point |
| --- | --- | --- |
| New UI | "Build [site/flow] for [audience] so they can [primary action]. Use this repo's design guidance and [references]." | Reuse confirmed product facts and content; resolve material direction gaps, then prove a representative implementation before expanding. |
| Improve an existing site | "Improve [pages/flow] using this repo's design guidance. Preserve the brand and functionality; implement the highest-impact improvements." | Inspect the running UI and existing decisions, prioritize observed composition/usability problems, and carry the authorized fixes through verification. |
| Substantial redesign | "Redesign [scope] for [goal]. Keep [content/functionality/constraints]; use [references] for direction." | Establish what may change, compare directions only where unsettled, and record the selected replacement before rollout. |
| Small fix | "Fix [specific problem] in [component/page] and verify its affected states." | Reuse the existing system, make the scoped correction, and use the short verification path. |
| Resume work | "Continue [issue/PR] from the recorded decisions and next step." | Check the current source and work item, reconcile stale evidence, and continue without repeating settled exploration. |
| Selected external design | "Implement this selected MagicPath/Figma design in [route], preserving [constraints]." | Identify the exact artifact/version and accepted decisions, integrate with the actual app, then verify the result. |

For an existing site that feels generic, diagnose concrete causes before editing:
content hierarchy, page composition, typography, spacing, imagery, and interaction
behavior. Relate each proposed change to the page's purpose and references;
"less AI-looking" alone is not a direction or a reason to replace intentional
project choices. An audit-only request still stops at findings.

## Establish and preserve context

Inspect the target surface, product truth, incumbent implementation, design files,
and relevant screenshots before choosing preserve, extend, or redesign.
Refinements preserve identity and behavior. Redesigns preserve product facts and
constraints while establishing a replacement direction. Missing `DESIGN.md`
alone does not mean the project has no established design.

For new UI or substantial redesign, recover a compact brief from existing project
facts before proposing a composition:

- Audience, purpose, and the primary action or understanding the page should enable.
- Real content, data ranges, images, and required states; identify missing facts or
  assets. Do not invent ratings, customer logos, results, prices, or business claims
  to make a mockup convincing.
- Visual identity, functionality, tokens, and constraints that must survive.
- A few relevant visual references, each annotated with the layout, typography,
  navigation, or image-treatment decision it informs, what to borrow, and what
  does not fit this product.
- An observable completion target for the requested page or flow.

Ask only for material missing decisions that would substantially change the
outcome; reuse accepted choices and make routine decisions. Small corrections
reuse the existing context. Keep imagery coherent with the selected direction.

For new UI, complete the applicable [design setup](setup.md). When direction is
unsettled, compare a few meaningfully different options against the user's goals
using the same content, constraints, and important states, then recommend one.
Use [UI/UX Pro Max](ui-ux-pro-max.md) or other reference tools
only when they help answer that question. Do not turn exploration into mandatory
wireframes, multiple tool imports, or an approval round for every routine choice.
Honor the [stack decision boundary](../stacks.md#add-the-stack-the-project-needs).

Read existing project records directly. If a selected tool loads additional
context, confirm its scope and freshness before relying on it.

| Record | Ownership |
| --- | --- |
| `PRODUCT.md` | Confirmed goals, users, platform, stack, constraints, and decisions |
| `DESIGN.md` or established design documentation | Shared visual rules, actual tokens, components, and references |
| A selected Figma or MagicPath project | Editable design work when used; record its actual URL and status |

Keep these records consistent rather than maintaining conflicting design systems.
Document chosen themes, typography, component/primitive flavor, and meaningful
interaction exceptions with their reasons. Retain useful rejected alternatives
when they prevent repeated exploration, at the relevant project or component
scope; a one-off adjustment is not a universal rule for unrelated sites.
Use the [visual decisions](../design.md#visual-decisions) to fill gaps.
Keep local consent, caches, credentials, and host trust out of shared records.

## Choose the smallest useful design surface

Start by inspecting the requested scope. For an all-screen review, inventory and
review every reachable screen before edits: purpose, primary action, shared
components, ordinary states, and observed problems. Mark inaccessible screens as
unreviewed. Do not infer the whole app from one polished screenshot. A narrow
component fix needs only its relevant uses and states.

For new UI or substantial redesign, reuse verified product goals, key flows,
constraints, and a small semantic-token foundation. Resolve missing decisions
before multiplying layouts. Classify each surface by its user's purpose: operate
a tool, read information, make a purchase/decision, or experience the work.
A product can contain several surface purposes; its dashboard and marketing page
need not use the same composition. Record the selected direction in the existing
design truth, without requiring a new document format for an established project.

Choose the medium that answers the question. Use a runnable representative screen
for layout, responsiveness, and behavior. Use MagicPath early by default for new
screens and substantial visual or layout changes as described below; use Figma
for requested editable design or existing context. A screenshot or generated
reference can guide direction but is not tested implementation.
Wireframes and high-fidelity mockups are conditional tools, not mandatory stages.

When direction is unsettled, `$prototype <concrete target and comparison>` can
explore a few meaningfully different versions in isolation. Select and refine
one before integrating it; preserve earlier variants unless removal is requested.
Do not invoke a planning skill merely to repeat settled context or introduce an
unnecessary confirmation gate. The reviewed Emil catalogue has no `prep-for-prod`;
production readiness is the project's verification work, not an invented selector.

For a new UI or substantial redesign, complete one representative checkpoint
before building out the full flow or multiple screens. Build only the smallest
slice needed to render and exercise it; do not wait until the full flow exists:

1. Render a representative screen or short primary flow with realistic content
   at the intended size. Capture both its normal state and an ordinary expanded
   state: an open row, populated editor, keyboard, sheet, or other likely condition.
   Compare the same theme, data, and viewport/device conditions; include relevant
   small and large targets without manufacturing states the interface does not have.
2. Judge the whole composition: task order, primary action, grouping, typography,
   density, spacing, navigation, and use of the screen. Then inspect controls,
   icons, feedback, and transitions. A technically valid component can still make
   the complete screen confusing or visually weak.
3. Exercise the main task and inspect ordinary content collisions, scrolling,
   focus/touch behavior, and applicable accessibility or motion. A sheet that
   looks good closed has not proved its expanded layout.
4. Resolve material in-scope failures and confirm the affected states before
   applying the pattern to the remaining requested screens. Revise the token or
   component foundation only where the evidence supports it. If evidence is
   unavailable, name the gap; do not report the checkpoint as passed.

This checkpoint reviews the composition before repetition makes a mistake
expensive. Promote recurring validated patterns to shared components, expand
through the requested screen/state inventory, then perform one focused final
review of the affected scope. Use [verification](verification.md) for evidence
and bounded correction; do not run every skill's full audit at each checkpoint.
Small refinements reuse existing context, make the scoped edit, and verify its
actual affected states without repeating setup or exploration.

If iterations keep changing the style without resolving the observed problem,
revisit its cause: missing content, the wrong composition, a conflicting rule, or
a misunderstood requirement. Correct that cause and recheck the affected states
instead of repeatedly running a broad polish command. Judge progress by concrete
user-facing improvements and evidence, not an aesthetic score alone.

ChatGPT, Codex, MagicPath, and Figma are roles and surfaces, not a fixed handoff
chain. This task-specific sequence was informed by a
user-provided screenshot of Lisa Demchenko's design process; its exact post
permalink was not provided. [Lisa's portfolio](https://www.demchenko.design/).
See also OpenAI's [guidance on lean, progressively disclosed instructions](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).

When using Figma, reuse the existing file/library and conventions. Use native
frames, components, variants, variables, and meaningful responsive/interaction
states rather than describing a flattened image as editable UI. Load the
applicable installed Figma skills before native writes or design-to-code reads.
Inspect actual tool schemas and access; capture-to-design has host limitations.
Use Code Connect or component mappings when they materially improve reuse.
Adapt generated code to the project's components and reconcile meaningful design
changes. If writes are unavailable, report that boundary without claiming the
Figma record was updated. [Figma tool guidance](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/).

For other design tools, apply the same boundaries: inspect the actual supported
operations, preserve existing work, record the selected artifact, and validate
any exported code in the application rather than treating the export as finished.

### Use MagicPath early

For new screen design/rendering or a substantial layout or visual revision,
use the MagicPath plugin early, after inspecting the product and existing
design context and before committing to implementation. Check actual available
plugin tools and load the applicable integration skill; a listed skill alone
does not prove plugin access. Reuse the verified project and relevant selected
artifact where possible. Provide permitted content, identity, tokens, required
states and constraints that must survive. Follow the integration's canvas and
revision rules; do not create duplicate projects or repeat exploration of an
already approved relevant concept.

Record actual plugin use and the relevant project, component and revision in
the existing design record or work item. Reading a skill or seeing a tool listed
is not plugin execution. If skipping, record a concrete reason there: for example,
the plugin is unavailable, access was denied, or the user declined its use; an
approved relevant concept already resolves the task; or the work is a narrow
nonvisual or minor correction where exploration adds no value. "Optional" alone
is not a reason. Continue with
the applicable in-app checkpoint and verification when the plugin is unavailable;
do not claim it ran. Do not require paid purchases, new credentials, public
sharing, or a new approval round for routine design choices to use this route.

### Bring a selected MagicPath design into the app

Before integration, record the selected project, component, and revision with
its URL in the existing design record or work item. Include the intended app
route, relevant viewports/states, accepted visual/interaction decisions, and
content or functionality that must survive. Transfer those references and any
permitted source/assets to the implementing agent; ChatGPT access does not
establish access in local Codex or another environment.

Inspect the connected integration's current capabilities. Retrieve the selected
revision where supported and confirm any export or installation plan matches it;
an operation without a revision parameter may resolve newer code. Resolve a
mismatch before integrating instead of silently using the latest canvas state.
Adapt source to the repository's components, tokens, routing, data, and dependency
owner, then perform the [representative checkpoint](#choose-the-smallest-useful-design-surface)
and applicable [verification](verification.md) in the actual application.

Record intentional integration changes in the same design record. The selected
canvas revision is a reference, and the application repository owns production
behavior after integration. Reconcile subsequent design changes explicitly;
do not assume automatic two-way synchronization or maintain competing design truth.

## Implement with clear owners

For every animation or motion task, load and apply the relevant
[Emil skills](emil-skills.md), including work within Fluid. Use matching planning,
implementation, and review guidance for the actual task. Preserve the adopted
interaction tokens and resolve conflicts explicitly; do not silently skip the
required guidance or run unrelated skill workflows.

Use Modern Web Guidance when browser compatibility, accessibility or performance
needs investigation. Check browser targets and fallbacks for that question.
For an adopted Fluid interface, use its [stack and component recipe](fluid.md),
read the matching craft section, and compose only the pieces that screen needs.
Use React Best Practices for fitting rendering and data-flow concerns, not to
impose Next.js on a Vite app. [Resource routing](resources.md) resolves overlap.

One existing set of tokens and intentional decisions controls the result. A
platform guide is not a reason to swap out an established primitive, nor is a
generic aesthetic warning a reason to replace approved typography or retime motion.
Correctness and accessibility issues still need evidence-based resolution.

## Review the rendered design

Use the representative screen already built for this task. For each problem,
identify the affected user action, make a focused change when authorized and
compare the same state again.

1. Read the first screen at phone and desktop widths. Lead with useful content.
   For example, a booking page should show what is available and how to reserve
   it. Cut a generic hero, slogan or feature grid if it pushes that work away.
2. Check every claim and label. Use specific verbs and real examples. Remove
   invented testimonials, decorative metrics and placeholder copy. Keep sample
   data clearly marked and out of production.
3. Look at the page as a whole. Use type, alignment, rhythm and relevant imagery
   to establish hierarchy. Question repeated icon tiles, floating pills, glow
   effects and nested panels. Keep each element that helps someone understand,
   compare or act. Preserve deliberate brand choices.
4. Try a long real title, an empty result and a populated or expanded state.
   Check keyboard focus, touch targets and reduced motion where relevant.
   [Verify in the intended runtime](verification.md) and record what you saw,
   including any states you could not inspect.

If the result still feels generic, use the bundled
[interface critique](../../.agents/skill-catalog/anti-ui-slop/SKILL.md) for a focused
second opinion. Follow its invocation rules and keep private material local.
An existing Impeccable installation is optional. No engine download or hook
setup is required for this review.

## Enable applicable automatic checks

Start with manual checks. For requested project hooks, review the commands,
dependencies and existing configuration. Respect host trust prompts and never
pretrust a hook in the template. Confirm execution on an applicable edit and
record any gaps. See [host support](https://developers.openai.com/plugins/build/plugins).

Keep detectors focused, preserve intentional choices with narrow supported
exceptions, and retain required quality checks. Do not suppress accessibility
or broad categories merely to produce a clean report. Add browser CI only for
meaningful repeatable coverage, not every optional design tool.

## Preserve a resumable handoff

Keep durable product/design choices in the established records and working
progress in the [current issue or tracked work item](../issues.md). Before a
handoff, context compaction, or completion, record the smallest useful summary:

- Requested outcome and scope; confirmed decisions, constraints, and exclusions.
- Current branch/artifact, work item, and revision; screens/components completed.
- Chosen skills/providers and modes, exact source/version when reviewed, and
  which capabilities were observed versus unavailable.
- Material findings, fixes, evidence links, unresolved decisions, and next action.

Do not copy an entire transcript or cache facts the next agent can inspect live.
The next session reads `AGENTS.md`, follows the matching ordered reads in
`docs/agent-map.json`, checks current source and evidence, and resumes the open
work. It should not repeat settled exploration or treat old captures as current.
Use the user's current delegation preferences and available models; assign
reviewers distinct questions and exact targets instead of conflicting redesigns.
Repository delivery follows [the Git workflow](../git-workflow.md), including
current-head verification and its risk-based auto-merge or high-risk
approval requirements.
