# Project template

<!-- template:project-name -->

<!-- template:source-only -->

A lean foundation for projects built with ChatGPT or Codex: repository
instructions, mise tasks, issue tracking, CI, and explicit setup across
development environments.
Choose the application stack when the project needs it. The
[TanStack guide](docs/tanstack.md) covers optional libraries and the
[design guide](docs/design.md) routes UI work to the bundled Emil collection.
After mechanical initialization, adapt generated-project guidance, docs, and
checks to the actual project; see [project adaptation](docs/project-adaptation.md).

## Project map

This repository is a stack-neutral foundation, not an application. Its Python
scripts initialize and check template infrastructure; they do not select a
product, application runtime, database, or deployment target.

| Concern | Entry point |
| --- | --- |
| Agent instructions and task routes | [AGENTS.md](AGENTS.md), [agent map](docs/agent-map.json) |
| Safe identity/config initialization | [project_init.py](scripts/project_init.py) |
| Generated-project navigation pruning | [project_adapt.py](scripts/project_adapt.py) |
| Configuration and route validation | [check.py](scripts/check.py), [agent_map.py](scripts/agent_map.py) |
| Regression tests and check commands | [tests/](tests/), [mise.toml](mise.toml) |
| Task status and resumable decisions | Owning GitHub issue/PR, or [local work items](docs/work/README.md) |

For a new thread or handoff, follow only the relevant sections of
[context recovery](docs/context.md). During project adaptation, replace this map
and the overview with actual product facts; keep unresolved choices explicit.
Do not copy current branch, CI status, or task progress into this stable overview.

## Start a project

For agent-led hosted setup, follow the [new project recipe](docs/new-project.md).
It guides the agent through creating the repository, initializing it, and
verifying the result. For human-led setup, use GitHub's **Use this template**
button to create a repository, then clone it.

1. Review `mise.toml`, install [mise](https://mise.jdx.dev/getting-started.html),
   and trust this checkout with `mise trust`.
2. Run `mise run setup` on first use. Run it again after changing pinned tools
   or dependency setup.
3. Preview initialization, substituting the new name and actual visibility:
   `mise run project:init -- --name my-project --visibility private`.
4. Apply with `--apply`, follow [project adaptation](docs/project-adaptation.md)
   to tailor generated guidance and applicable checks, run affected checks, then
   commit.
5. Follow [repository setup](docs/repository-setup.md) for GitHub settings,
   Renovate access, a real validation PR, and required checks.

Public projects must select `--visibility public`. CI is portable across owners;
private projects outside `spencer-life` also need the public Renovate config
unless they can access the shared preset.
Initialization checks the new Git remote and refuses to modify this template.
GitHub copies files; it does **not** copy repository settings, bot access, secrets,
or a Codex environment.

For a project kept entirely on your machine, copy the tracked template files into
a fresh Git repository and initialize with `--visibility local`. This removes
active GitHub CI and Renovate config and keeps work items in versioned Markdown.
Follow [local project setup](docs/local-projects.md); no GitHub remote is needed.

See [template maintenance](docs/template-maintenance.md) when updating the foundation.

<!-- /template:source-only -->

## Commands

| Command | Purpose |
| --- | --- |
| `mise run setup` | Install repository tools and validate configuration |
| `mise run format` | Format Python and TOML files |
| `mise run format:check` | Check formatting without modifying files |
| `mise run lint` | Check Python, Markdown, and repository configuration |
| `mise run test` | Run repository tests |
| `mise run ci` | Run the repository's complete core checks |
| `mise run security` | Scan Git history and audit workflows |

The initial CI checks template infrastructure. Add real application checks to
`mise run ci` as the project grows. Build and typecheck tasks belong to stacks
that use them; this base does not invent empty tasks.

See [environment setup](docs/environments.md), [issue workflow](docs/issues.md),
[Git and maintenance workflow](docs/git-workflow.md), [stack choices](docs/stacks.md),
and [secret handling](docs/secrets.md).
