# Optional local tooling pilots

The repository's `ci` and `security` tasks remain the validation contract.
These pilots are opt-in manual commands. Setup and CI do not invoke them, install
Git hooks, or change Git configuration. Existing repositories adopt them only
after reviewing their own tasks and hook ownership.

## hk and jactionlint

```sh
mise run pilot:check
mise run pilot:workflows
```

The tasks pin hk 2.5.0 and jactionlint 2.0.2. The latter is the first complete
2.0 binary release; review newer releases before changing the pin. Neither is a
floating global requirement. hk's matching 2.5.0 Pkl schema is bundled with that
binary. Its published package does not contain the jactionlint builtin shown by
newer documentation, so `hk.pkl` uses a custom structured command.
Use `github:jdx/jactionlint` explicitly: the bare registry name was added after
the repository's minimum Mise 2026.9.17 and fails on that supported version.

Only the `check` hook is declared: checks do not fix, stage or stash files.
`--safe` checks declared command effects; it is not a sandbox or proof that a
command is harmless. Review this configuration before execution. Do not run
`hk install` in the template checkout or globally. Linked Git worktrees share
hook metadata; use an independent disposable repository for any later hook trial.

hk selects Python, TOML, Markdown and actual `.github/workflows/*.yml`/`*.yaml`
files. Workflow selection excludes `.template/ci.public.yml`: it is a starter
asset, not an active workflow in a generated local project. `pilot:workflows`
reports intentionally inapplicable when no active workflows exist. The existing
security task deliberately audits the public starter asset too.

jactionlint runs offline with the correctness profile and no baseline. It adds
checks to those of actionlint; parity on a small corpus does not justify removing
actionlint. Keep actionlint, zizmor, Gitleaks and full repository checks until
matched-version comparisons cover real workflows, reusable callers, expression
errors and inline shell/Python. Base setup explicitly provides the existing Pyflakes and uv pins through Mise's
`pipx:pyflakes` compatibility backend (an isolated PyPI install). This setup
is qualified with both minimum Mise 2026.9.17 and Mise 2026.10.7. Both
runners require its executable and pass the resolved path to their linter;
missing Pyflakes blocks active workflow checks instead of silently dropping
inline Python coverage. The hk workflow step uses the same guarded pilot runner.
These project tools do not alter global tool declarations or OS Python.
External ShellCheck remains a separately installed integration; record its
version or missing coverage. Online audit rules and automatic fixes need a
separate scoped review.

Both pilot commands above require reviewed config and installed prerequisites,
network access only for missing tools, and relevant workflow files. Exit `0`
means the selected checks passed; the workflow runner explicitly reports
intentionally inapplicable when no active workflow exists. Nonzero requires
inspecting the linter/tool/platform error, not dropping coverage. The ordinary
`ci` and `security` contract must still pass separately. For changed-file feedback,
use an established project task with its declared tool environment; do not repeat
version pins in `mise exec` arguments or bypass the lock's Python identity.
Record exact revision and passed/failed/skipped/unavailable coverage using
[executor-owned validation](environments.md#executor-owned-validation).

## Optional Rust cache experiment

This foundation is not a Rust project. Do not install mr-boxington, change Rust
ownership, set a global wrapper, relocate targets or clean Cargo caches here.
Consider a separate repository-local experiment only when repeated Cargo builds
in an active Rust project provide a useful baseline.

1. Record the existing rustup/toolchain, target directory, build mode/features,
   target triple, lockfile and any sccache wrapper. Confirm a clean isolated
   checkout and preserve its original `.cargo/config.toml`.
2. Review and pin a released mbx version from its
   [official installation guide](https://mr-boxington.jdx.dev/installation).
   Prefer explicit `mbx build`/`mbx check` invocations first, with process-only
   `MBX_TARGET_VIEWS=false` and `MBX_GC_AUTO=false`. This prevents automatic target
   adoption and post-build collection. Use a disposable cache directory and retain
   the current rustup owner; Mise's `rust = { mr_boxington = true }`
   integration is a different ownership decision.
3. Compare equivalent cold/warm commands and cache statistics, then change a
   source file. Measure cache reuse across worktrees and disk growth. Run the
   project's correctness gates separately. Cargo 1.100's cache-seeding feature
   is distinct; do not assume it works on an older Cargo.
4. Stop using the explicit mbx commands to roll back. Restore the saved local
   Cargo configuration if the experiment changed it; retain cache data until
   deletion is separately requested. No speculative cache cleanup is part of
   adopting this template.

For upstream details, consult the official [hk index](https://hk.jdx.dev/llms.txt)
and [jactionlint index](https://jactionlint.jdx.dev/llms.txt) only for relevant pilot
questions.
