# Contributing

Review and trust `mise.toml`. Run `mise run setup` on first use, after changing
pinned tools or dependency setup, or when required tools are unavailable. Follow
[the Git workflow](docs/git-workflow.md) for focused branches, stacked PRs,
delivery, and cleanup. Local projects deliver to local `main`; hosted projects
deliver through PRs within authority.

Use the [appropriate tracker](docs/issues.md#choose-a-tracker). Describe the
problem and acceptance criteria there. A trivial, self-contained PR can track
its own work.

Run affected checks before submission. Use `mise run ci` for changes to setup,
tasks, or validation scripts, and `mise run security` for workflow/security changes.
For documentation-only edits, lint the changed Markdown files with
`mise exec -- rumdl check <files>`. Report blocked checks explicitly. Include the
resulting behavior, validation and any related issue or work item in the PR description.

The ignored `.issues/` directory is a local mirror of GitHub issues; do not commit
it. Tracked work items under `docs/work/` may be committed. Do not commit secrets,
dependencies, build output, or machine configuration. Commit lockfiles and reviewed
dependency build policies. Publishing, merging, releases, and deployments follow
user authorization and effective rules.

Each generated project must choose its license and update its documentation,
security reporting route, and application checks during initialization.
