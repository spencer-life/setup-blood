# Emil skills: required motion guidance

For every motion task, load the relevant full Emil skill and required references.
The recurring web skills are [bundled and indexed](../skills.md#bundled-selectors-and-entry-points);
there is no setup download on ordinary tasks. Give the selected skill a concrete
target and outcome. Preserve its upstream contract, including explicit-only
selection, audit-only output, and stopping for a requested prototype choice.

## Select one job

Start with the [bundled index](../skills.md#bundled-selectors-and-entry-points)
and read the matching upstream skill and its applicable references. The template
includes the complete [Emil collection](https://github.com/emilkowalski/skills).

- For new web motion use `emil-design-eng`. Use `gestures` for direct manipulation,
  `choreograph` for a group of elements, or `fix-layout-shift` for unexpected
  movement. Check reduced motion, rapid reversal, keyboard use and cancellation.
- For existing motion use `improve-animations`. Its `review` and `find` modes
  report findings. `audit` produces plans only. Use `interrupt` to repair reversals,
  `remove` to subtract motion, and `performance` to diagnose frame drops and
  implement fixes only when requested.
- For phone browsers use `mobile-native` or `apple-design` as applicable.
  Use `animate-expo` for React Native / Expo and `write-swift` for Swift.
  Label browser, simulator and device evidence [separately](verification.md#match-the-actual-platform).

Respect explicit selection in the archived upstream copies of `ask-emil`, `learn-taste`, `pick-ui-library` and
`prototype`. A request for motion alone does not select them. Use the
[discovery fallback](../skills.md) when the host cannot invoke an eligible skill.
Follow the project's installer and tool permissions for optional browser,
recording and platform dependencies.

## Resolve overlap without editing the skills

Reuse the accessible component or primitive the app already uses when it fits.
For an unresolved choice, see [resource routing](resources.md).

Preserve adopted Fluid components/tokens. Emil informs purpose, restraint,
implementation, and review. Use the [rendered design review](workflow.md#review-the-rendered-design). Resolve a
concrete conflict against product requirements, accessibility, and the established
system; do not average competing timings or independently redesign the same control.

Read the adopted component's behavior before applying a generic recipe. Do not
add a second press, hover, enter/exit, or measured-collapse effect it already owns.
For example, preserve Fluid's button-press feedback rather than adding a generic
scale-on-press recipe. An intentionally chosen component choreography can differ
from a general timing/easing recommendation; assess actual usability and reduced
motion before changing it. Reading Fluid guidance does not authorize adopting it
into an established non-Fluid application.

Treat library-internal performance claims as version-sensitive. Check the
application's installed version, matching publisher guidance and actual
animation path. Support a performance
finding with an applicable browser/device trace. Current [Motion transform guidance](https://motion.dev/docs/react-animation#transforms)
describes accelerated independent transforms, while its [performance guide](https://motion.dev/docs/performance)
documents browser exceptions. Neither shorthand syntax nor the library name alone
proves which thread an animation uses. Preserve working components and the
unchanged upstream skill sources while resolving the concrete technical claim.

Audit-only requests stop at findings. Already-authorized implementation continues
through a separate correction phase; a review does not authorize unrelated fixes.
Use [resource ownership](resources.md) and the [design workflow](workflow.md).
No skill creates deployment, publication, credential, or merge authority.

## Reusable motion examples

For reusable web motion, prefer the shared provider. If unavailable, follow
the [Animation Playground fallback](../../.agents/skill-catalog/animation-playground/SKILL.md).
Search by behavior or use the requested ID. Retrieve the chosen implementation
through the plugin and verify its checksum before editing. If the tools are
unavailable, the [JSON catalog](https://animation-playground.ketamized.chatgpt.site/ai/index.json)
links to each brief and complete source. No rendered gallery is required.
Preserve licensing, keyboard and touch behavior, reduced motion and the
project's design system. Record the recipe ID and verify the integration.

## Review and install in the project

The selected packages are already complete. Their pinned source is recorded in
[the manifest](../../.agents/skill-sources.json), not a personal absolute path or
mutable installer selector. Updates replace reviewed whole directories without
rewriting their content. Preserve all upstream invocation restrictions and
resources; follow [source maintenance](../skills-maintenance.md).
