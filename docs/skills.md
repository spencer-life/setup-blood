# Choose one skill for each task

Select guidance automatically from the request and installed stack. No skill
name from the user is necessary. Respect disabled providers and invocation
restrictions. Use only the most specific applicable workflow.

1. Check the host's active project and shared providers. Use one eligible
   provider per name. Shared providers own Agent Browser, Playwright, React
   best practices, Emil web motion, phone and Apple design, component selection,
   UI stress tests, Impeccable, Animation Playground, GitHub CLI, mise and skill
   discovery. Avoid adding local duplicates.
2. For absent providers, consult an applicable reviewed fallback only when
   permitted. Read the full `.agents/skills/<name>/SKILL.md` for an active
   project package or `.agents/skill-catalog/<name>/SKILL.md` for an inactive
   [catalog source](../.agents/skill-catalog/), then just the required resources.
   Never use the catalog to work around an explicit-only or disabled provider.
   Use product documentation or existing project controls when needed.
3. Preserve the existing design system. A small fix does not warrant a full
   visual audit, a new palette or a motion quota. For a browser compatibility,
   accessibility or performance question, retrieve the applicable platform
   guidance. Avoid routine network searches before ordinary edits.

## Bundled selectors and entry points

| Package name | Select for |
| --- | --- |
| `fluid-functionalism` | Evaluate or use Fluid components and their interaction rules |
| `modern-web-guidance` | Specific browser behavior, compatibility or performance questions only |
| `vercel-react-best-practices` | React performance; apply Next.js/server rules only to matching architectures |
| `emil-design-eng` | Build and polish web interactions, feedback and transitions |
| `animation-playground` | Search and verify reusable web animation source through the plugin or public JSON |
| `choreograph` | Coordinate multi-element motion and staggered sequences |
| `gestures` | Drag, swipe, release velocity and interruptible sheets |
| `fix-layout-shift` | Diagnose and fix unexpected layout movement |
| `ui-research` | Research UI patterns and compare evidence for a specific question |
| `ask-emil` | Explicit only. Choose a suitable Emil workflow |
| `learn-taste` | Explicit only. Turn design feedback into scoped project guidance |
| `apple-design` | Apple-inspired interaction principles for the web, not native Swift implementation |
| `mobile-native` | Web-on-phone interactions, not a substitute for native-platform evidence |
| `prototype` | Explicitly requested, isolated UI variants; integration follows the user's choice |
| `break-ui` | Requested adversarial UI fixtures and reports, not unsolicited production fixes |
| `typeui-fundamentals` | A concrete hierarchy, control, spacing, typography, feedback, or accessibility gap |
| `shadcn` | shadcn/ui registry components, presets, composition; upstream `user-invocable: false`, so do not advertise `$shadcn` as a universally callable selector |
| `pick-ui-library` | Use the eligible shared provider for unresolved needs. The archived upstream variant is explicit-only |
| `improve-animations` | Review, audit, find, remove, interrupt or diagnose performance. See [motion modes](design/emil-skills.md#select-one-job) |
| `animation-vocabulary` | Precise language for describing and reviewing animation |
| `ask-sonner` | Sonner toast interactions and usage |
| `animate-expo` | React Native / Expo motion, not web-browser animation |
| `write-swift` | Native Swift work when the actual project uses Swift |
| `gsap-core` | GSAP-specific core guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-frameworks` | GSAP-specific frameworks guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-performance` | GSAP-specific performance guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-plugins` | GSAP-specific plugins guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-react` | GSAP-specific react guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-scrolltrigger` | GSAP-specific scrolltrigger guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-timeline` | GSAP-specific timeline guidance when the project uses GSAP; preserve existing motion ownership |
| `gsap-utils` | GSAP-specific utils guidance when the project uses GSAP; preserve existing motion ownership |
| `vercel-composition-patterns` | React composition APIs and reusable compound components when relevant |
| `tinte` | Design-system theme/preset reference when applicable |
| `building-components` | Accessible reusable component APIs and library architecture |
| `anti-ui-slop` | Evidence-based product-specific interface critique when relevant |
| `agent-browser` | Website inspection, screenshots, interaction, and verification with available runtime |

Names identify packages, not commands or proof of activation. Project responsibilities and
conflict resolution remain in the task's canonical guides. Installed does not
mean applicable, executed, or authorized to deploy, publish, install hooks, or
change access. Reuse one provider per skill; inspect duplicate/global/plugin
providers rather than changing the user's configuration.

## Invocation and portability

During [project adaptation](project-adaptation.md), the agent previews
`mise run project:adapt -- --scope ui` once dependencies are declared and
reruns it with `--apply` within the authorized setup. Recheck after stack
changes. Commit the resulting moves with the project. Codex can discover
packages under `.agents/skills/` without installing a new copy or asking
the user for names. Keep the catalog outside discovery and validate actual
selection in a fresh session.

The reviewed specialist set uses root package dependencies for GSAP (including
framework variants), React composition, Expo/React Native, Sonner and shadcn.
A shadcn config also activates shadcn, and an adopted `@fluid` registry adds
Fluid. A root Swift package or Xcode project selects Swift for UI work. Review
nested workspaces and other platform layouts separately. Keep host-specific
configuration out of the committed selection. Check global and plugin overlaps
on each host before applying changes. No script reads or writes user settings.

Archived `ask-emil`, `learn-taste`, `pick-ui-library` and `prototype` retain
their upstream explicit-only contract. They are excluded from automatic
project activation. Ordinary tasks use eligible providers or direct project
guidance. Never add overrides to the upstream packages.

For ChatGPT without native repository-skill activation, follow the index with
available GitHub/file tools: read the entire selected `SKILL.md` and needed
references at the same revision. This applies the source without installing a
ChatGPT plugin. Preserve explicit-selection restrictions and report missing
runtime/tool access separately. A global installation does not travel to Cloud;
these committed packages do, but binaries, credentials, browsers, and caches do
not. Configure actual runtime needs through the project's environment setup.

The complete upstream skill directories are byte-for-byte copies. Source commits,
source-directory Git tree hashes, and licenses live **outside** those directories
in [the source manifest](../.agents/skill-sources.json) and
[license notices](../.agents/skill-notices/). Keep repository policy outside skill
bodies. Use [maintenance](skills-maintenance.md) for additions, updates, or pruning;
never replace a full skill with a summary or link-only wrapper.

## Inspect copied guidance and invocation

Run `mise exec -- python scripts/skill_packages.py` for offline source-tree and
notice verification; `mise run lint` and `mise run ci` include it. This detects
added, removed, changed, or symlinked package files and executable-mode drift on
the supported POSIX checkouts. It does not execute skills or test external tools.
Keep runtime caches outside these pristine source directories.

For a single selected directory, set `SKILL_DIR` to its actual path:

```sh
mise exec -- python - "$SKILL_DIR" <<'PY'
from pathlib import Path
import sys
root = Path.cwd().resolve()
skill = Path(sys.argv[1])
for path in (skill, skill / "SKILL.md", skill / "agents/openai.yaml"):
    if not path.resolve().is_relative_to(root):
        raise SystemExit("skill path escapes project")
print("project-local path:", skill.resolve())
if not (skill / "SKILL.md").is_file():
    raise SystemExit("missing SKILL.md; installation not verified")
PY
```

Absent optional `agents/openai.yaml` is normal; do not create one just for this
check. Use the actual host to verify listed names, paths, parse errors, and a
matching authorized invocation. Native discovery is distinct from model selection,
script execution, and application validation.

Official [skill format and discovery](https://learn.chatgpt.com/docs/build-skills),
reviewed October 20, 2026. For substantive JS/TS, also follow the existing
[dependency-provided Intent route](stacks.md#dependency-guidance-and-tanstack).
