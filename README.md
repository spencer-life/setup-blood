# setup-blood

[Project instructions](AGENTS.md) | [Issue workflow](docs/issues.md) | [Development setup](docs/environments.md)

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
