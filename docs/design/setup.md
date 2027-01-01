# Set up design guidance for a project

The [selected full skill packages](../skills.md#bundled-selectors-and-entry-points)
ship in the reviewed catalog with their resources. Do not reinstall them
or copy instruction summaries into project docs. Read the selected `SKILL.md`
and applicable references from the actual checkout.

## Select the applicable set

Start with the [product brief](workflow.md#establish-and-preserve-context).
Use Modern Web Guidance for unresolved browser questions and React Best
Practices for applicable React work.
Follow [the component guidance](resources.md#stack-layers) when a control
needs more than native behavior. Preserve established systems.

For every motion task, follow [Emil routing](emil-skills.md). The bundled
`animate-expo` and `write-swift` guidance applies to the corresponding native
projects. Check for the actual runtimes and [optional tools](resources.md)
separately.
TypeUI fills concrete principle gaps; it does not replace the existing system.
Do not run all reviewers or every command on each edit.

## Configure the application separately

When using Fluid, follow its full skill and [project recipe](fluid.md).
Install selected components only in the real application, using its package
manager. Check the [visual decisions](../design.md#visual-decisions) and
[UI icon policy](resources.md#ui-icons).

Inspect each selected skill's actual runtime requirements. Fluid scripts need
their documented runtimes. Agent Browser needs its CLI and browser. Modern Web Guidance's search tool
needs its documented runtime/network; use generic non-sensitive queries and
`DISABLE_TELEMETRY=1` for private project queries. Network or install permission
is separate from skill selection. Use the skill's documented fallback and report
unavailable execution; never claim a script ran from reading its instructions.

Check the Animation Playground plugin in a new chat when using it for motion.
If its direct JSON fallback is needed in a restricted Codex Cloud environment,
the host to allow under **Network access → Additional allowed domains** is
`animation-playground.ketamized.chatgpt.site`. Test access to the
[public index](https://animation-playground.ketamized.chatgpt.site/ai/index.json)
separately from plugin access.

Start without automatic hooks. Enable only reviewed project-local hooks when
within scope, with host trust and existing ownership checked through the
[hook workflow](workflow.md#enable-applicable-automatic-checks). No template hook
or subagent registration is implied by copying reference files.

## Verify what is actually ready

Check pristine package integrity, native discovery, runtime access, application
wiring, and actual behavior separately. Codex can select a bundled skill; ChatGPT
can read the same full source through its repository connector when native
selection is unavailable, subject to the skill's invocation restrictions.
A repository directory is not a ChatGPT plugin. Follow [environment setup](../environments.md).

Preserve upstream metadata exactly. Do not add `allow_implicit_invocation`
overrides, edit explicit-only flags, or change global copies. Missing optional
metadata is not an incomplete skill. Read [skill maintenance](../skills-maintenance.md)
only for a real missing provider or reviewed update. Product/design decisions stay
in existing project records; upstream workflows stay in their full skill packages.
