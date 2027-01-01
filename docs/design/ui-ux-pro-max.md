# Optional UI/UX Pro Max exploration

Use the original [UI/UX Pro Max skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
when the user selects it or unresolved design direction would benefit from its
style, palette, typography, and product-pattern searches. It is not required for
every new UI repository or before every implementation. Start with the user's
goals, audience, platform, preferences, references, and constraints; preserve
established design decisions during refinements.

## Reuse or deliberately install upstream

Check [skill discovery](../skills.md) and reuse an enabled upstream installation
when suitable. Load the full `SKILL.md` and needed references before use. The
bundled search scripts need Python 3; verify execution and required assets rather
than assuming the skill's name establishes availability.

For a repeatable project/Cloud installation, inspect the current upstream
installer or skills CLI for supported project scope and complete resources.
Follow [design setup](setup.md) and record what was actually installed. Do not
copy only `SKILL.md` while omitting the scripts/data it references.

Inspect the actual install footprint before running a new installer. The
[source reviewed on 2026-10-13](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/7246805992a42b7bba37d4cac83b01416f0c6c44/cli/src/utils/template.ts)
copies the main skill plus six sibling skills, even for one selected platform.
Its CLI supports `uipro init --ai codex --dry-run`; use that only after verifying
the selected distribution's help and executable. A request for this one optional
skill does not imply a seven-skill install. Review selective project setup and
complete resources through [skill discovery](../skills.md), or reuse an existing
suitable provider instead of widening the install.

The previously reviewed upstream **machine-wide** recipe remains available only
when global setup is explicitly selected:

```sh
npx ui-ux-pro-max-cli@latest init --ai codex --global
```

This writes under the user's home directory, not the repository. The reviewed
Codex target is `~/.agents/skills/ui-ux-pro-max/`; verify current installer output
and preserve existing customizations. Do not run this global command automatically
as part of template initialization or change machine-wide settings for a project.
Keep upstream skill content intact rather than maintaining a fork in guidance.

Preserve existing explicit-selection restrictions and user enablement choices.
For a new repository copy, keep the complete upstream package and metadata
unchanged; do not merge invocation flags into it. This optional route requires
explicit selection without modifying the source to enforce it. Native host
controls, when needed, require separately reviewed setup outside the package.

Use `$ui-ux-pro-max` in the Codex task or delegation input when selected. Follow
native/manual guidance and unavailable-tool rules in [skill discovery](../skills.md)
for other hosts. A global installation does not travel with Git clones or prove
Cloud availability. Keep optional machine setup separate from `mise run setup`
and CI, and record the resolved version when an installer follows `@latest`.

## Explore only the unresolved question

Use the installed skill's design-system search for a new product/page or broad
visual question. Compare a few relevant choices and recommend one based on the
user's goals, not generic novelty. Use domain searches for focused questions and
stack guidance only for the established implementation stack.

For a verified project-local copy, its search entry point is:

```sh
python3 .agents/skills/ui-ux-pro-max/scripts/search.py "<focused question>" --design-system
```

Resolve the real installed path first. Use the loaded version's supported
`--domain <domain>` or `--stack <actual-stack>` for narrower questions. Ordinary
search returns candidates; `--persist` writes records and needs reconciliation
with existing design truth. Do not rerun broad design-system search on every fix.

Treat search results as candidates, not live evidence of an external site's
current appearance. Verify fit and record selected decisions in existing project
design records. If using upstream persistence, reconcile its output with
`DESIGN.md` and actual tokens rather than creating competing sources of truth.
Continue with a [representative screen and focused review](workflow.md) when
implementation is in scope; a Figma import is not required.

Installer reference previously reviewed on 2026-10-06: upstream
[source](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/477bcb28c9812b385cb51a4605ddf30d7b2266e2),
[CLI documentation](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/477bcb28c9812b385cb51a4605ddf30d7b2266e2/cli/README.md),
and [npm package](https://www.npmjs.com/package/ui-ux-pro-max-cli), version 2.15.0.
Recheck upstream behavior when the installed version differs.

The October 13 candidate's [source package metadata](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/7246805992a42b7bba37d4cac83b01416f0c6c44/cli/package.json)
says `2.5.0`, while the prior review above records published `2.15.0`. The current
published distribution was not verified in this review. Retain the historical
record, resolve this source/distribution mismatch before an actual install, and
record the version and output actually used; do not infer a downgrade or update.
