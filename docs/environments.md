# Development environments

Use the same repository instructions, revision, and check contract in ChatGPT,
local Codex, and Codex Cloud. The available tools differ; the requirements do not.

## Start here in every environment

1. Confirm the target repository, branch/current full SHA, and requested scope.
   Read root `AGENTS.md`, applicable nested instructions, and relevant README
   sections through the available file or repository tools.
2. Follow only the task-relevant documentation routes. New repositories use
   [new project setup](new-project.md), then [project adaptation](project-adaptation.md).
   UI work uses [design guidance](design.md); every animation or motion task uses
   the relevant [Emil guidance](design/emil-skills.md).
3. Inspect actual capabilities before choosing tools. Reading access, writing
   access, a full checkout, execution, network access, and authentication are
   separate capabilities. Identify the executor from available environment and
   workspace evidence; a restricted sandbox can also run locally, and loading a
   cloud guidance skill does not move execution. Use supported project-local
   caches or setup when appropriate without bypassing access restrictions.
4. Complete supported work directly. Start or hand off to an execution environment
   only for an unmet need such as running checks, installing project dependencies,
   or inspecting machine-local state, and follow the user's task/model approvals.
   Do not create another task merely to read repository files or use an available
   GitHub operation.
5. Report the resulting branch/commit or patch, exact-revision validation,
   unavailable required coverage, and the next action. Another environment must
   be able to resume without access to private chat history or personal files.

## Choose tools by capability

| Environment/capability | Preferred route | Boundary |
| --- | --- | --- |
| Local Codex with a checkout and shell | Git for checkout, diff, branch and commit work; authenticated `gh` or `gh api` for supported GitHub operations; repository mise tasks for execution | Verify installed tools and existing authentication. Do not expose credentials or rewrite working authentication. |
| Codex Cloud with a prepared checkout | Its available shell, Git and repository tasks; authenticated GitHub CLI/API or exposed integration when actually available | Check network, credentials, writable paths and tool availability. Local PC tools, credentials and global skills do not automatically exist here. |
| ChatGPT with GitHub connector/MCP | Exposed repository/file/issue/PR tools for supported reads and authorized writes | Inspect tool schemas. A read-only fetch tool cannot perform arbitrary API writes. Do not invent endpoints or assume connector credentials are available to a shell. |
| Any environment with an authorized API client | Supported GitHub API operations through the existing authenticated client | API access is conditional on real tool support, permissions and network access; never extract connector tokens or create credentials as a workaround. |
| GitHub access without execution | Inspect source, review diffs, and prepare or commit authorized reviewable changes through supported tools | A reconstructed text snapshot is not a complete Git checkout or evidence that tests ran. Hand off only the missing execution. |
| Shell without GitHub access | Implement and validate in the available checkout, preserving unrelated work | Leave remote operations pending and provide the exact patch/commit and blocker. |
| No repository access | Use user-provided source, or request the missing repository connection/files | Do not invent repository facts. |

Prefer an available CLI/API/MCP operation over browser UI. Use an authorized
browser fallback only when the supported direct tools cannot perform the needed
step. Missing tools do not authorize installs, new credentials, permission changes,
or extra tasks outside the user's scope. Existing trusted evidence can be reused
under [executor-owned validation](#executor-owned-validation).

## Repository search

Use `bgrep` for repository text/code search and `bfd` for file discovery when
available, verified compatible with the requested operation, and beneficial.
Use `rg` (ripgrep) or `fd` for unsupported options, uncertain completeness,
repository requirements, or when Blood is unavailable. Preserve existing scripts,
flags, output semantics, and exit codes. Verify coverage and freshness before
concluding that no matches or files exist.

Blood is an optional environment capability, not a repository dependency or
setup requirement. Persistent search caching is opt-in only for explicitly
trusted development roots after freshness, ignore handling, and privacy have
been verified for the installed version. Do not cache credentials or personal
directories. Do not change cache defaults or silently substitute tools in scripts.

### Optional prepared cloud search shims

For an explicitly opted-in Linux x86-64 Codex Cloud or Dot development image,
use the upstream [Blood adoption tool](https://github.com/anomalyco/blood/tree/v0.0.28/apps/blood-tools)
to route only `rg` and `fd`. This is environment provisioning, not part of
`mise run setup`, CI, project installation, or every agent task. Repositories
that need exact original semantics use the original tools as before.

With original `rg` and `fd`, Clang/LLD, native system development headers,
`curl`, `tar`, and `sha256sum` available, add this optional line to an existing
image install script **after** its setup; do not replace that setup:

```sh
sh scripts/cloud-blood.sh
```

Use a reviewed checkout of the template if the target repository lacks this
script. The installer pins the official v0.0.28 compiler and source archive,
stable bgrep/bfd archives, and verifies SHA-256 before extraction. It builds
the guarded `blood-tools` source (the older standalone 0.2.1 archive can replay
partially consumed input), uses only its generated shims, and leaves existing
executables untouched. Where download policy blocks an official host, supply
an approved directory containing those same named archives as the sole script
argument. Do not relax network restrictions or fetch a different build.

Configure the prepared environment to export the following in the actual
agent process and its noninteractive shells, not only `.bashrc`:

```sh
export PATH="$HOME/.local/share/cloud-blood-search/v0.0.28/shims:$HOME/.local/share/cloud-blood-search/v0.0.28/bin:$PATH"
export BGREP_NO_CACHE=1 BLOOD_CALLS=off
export BLOOD_SHIM_LOG="$HOME/.local/share/cloud-blood-search/v0.0.28/log/fallback.log"
```

Use `BLOOD_SHIM_OFF=1 rg ...` or `BLOOD_SHIM_OFF=1 fd ...` for explicit bypass;
remove the prepared PATH entries or use upstream `blood-tools unshim --dir
"$HOME/.local/share/cloud-blood-search/v0.0.28/shims"` to roll back. Preview
shims and persistent search caching remain off. For validation, run
`blood-tools status --dir "$HOME/.local/share/cloud-blood-search/v0.0.28/shims"`
and compare an ordinary search, no-match exit status, `fd` output, bypass,
and unsupported-option fallback on a disposable fixture in a fresh agent
session; check actual executable paths with `command -v`. Only then publish
the changed environment. A prepared Codex Cloud image and the managed Dot
computer are separate environments, and no setup here changes existing tasks.

## Portable skill guidance

Keep the generated project's `AGENTS.md` routes short and explicit. Commit
selected project-local skill bodies, needed references, licenses, and metadata
when the setup calls for installation; do not depend on personal absolute paths,
global installs, or symlinks outside the repository. Follow [skill discovery](skills.md).

Local Codex and Codex Cloud should verify project skill discovery and effective
invocation metadata. ChatGPT should use an exposed skill when available or read
and apply the same reviewed repository skill and references through its connector.
Repository YAML does not install a ChatGPT plugin or guarantee native activation.
Report unavailable scripts or runtime capabilities separately from applying
written guidance. Never silently omit required guidance because a native selector
is unavailable.

## Local Codex

Review `mise.toml` and project scripts. Trust this checkout once with `mise trust`;
run `mise run setup` on first use, after changing pinned tools or dependency
setup, or when required tools are unavailable. Global skills and credentials can
help but are not prerequisites for understanding this repository. Authenticate
using the machine's existing approved mechanism; never rewrite credential helpers
as a setup workaround.

## Codex Cloud

Connect the generated repository and select its environment. After reviewing and
trusting its config once with `mise trust`, use the tested install script from the
repository root:

```sh
mise run setup
```

Install mise in the environment image using its [official installation
method](https://mise.jdx.dev/getting-started.html). The setup task installs pinned
repository tools and any project dependencies it explicitly owns. Setup needs
network access to tool distributions and, when configured, dependency registries.

Publish after testing setup; new tasks use that prepared filesystem. Background
repository refresh preserves caches without rerunning installation or startup.
When the reusable setup changes, edit the environment, test it, and republish.
Start a new task to use the update; existing tasks retain their own state.

Before substantive cloud work, choose a private recovery destination and follow
[verified recovery checkpoints](git-workflow.md#verified-recovery-checkpoints).
Push reviewed progress before long tests. A published environment provides setup
for new tasks. It cannot recover another task's uncommitted files. OpenAI describes a limited saved-VM recovery window; see
[Using Codex Cloud](https://help.openai.com/en/articles/20001545-using-codex-cloud).
Do not rely on this window instead of a verified off-worker checkpoint.

Keep credentials in environment settings, never files. Do not assume setup secrets
or shell exports survive into tasks. Verify network access and GitHub capability
separately. Repository setup must not push Git changes, release, deploy, modify
issues or GitHub settings, or change machine-wide policy. Keep tool versions and
task definitions project-local.

This template supplies repository setup tasks; it does not create or configure a
Cloud environment for a particular account.

## ChatGPT starting prompt

Paste this with a connected repository or provide the files it requests:

> Work in OWNER/REPO. Read AGENTS.md, applicable nested instructions, and relevant
> README.md sections. Follow docs/environments.md and the task-specific routes. Detect
> whether you have a checkout, shell, network access,
> and GitHub authentication. Use repository mise tasks where execution is
> available. Follow docs/skills.md to select relevant available skills when they
> apply. Follow docs/issues.md for meaningful work. Prepare reviewable changes
> within my authorized scope, and report validation you could and could not run.

Repository connections differ in read/write and execution capabilities. Check the
available tools before choosing an execution path.

References: [Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
and [mise installation](https://mise.jdx.dev/getting-started.html).

## Executor-owned validation

The coding executor runs applicable checks in its own environment, including
local Codex and Codex Cloud, using repository mise tasks. Inspect the changed
area and current task definitions to select core, security and specialist
coverage; `mise run ci` alone does not imply `mise run security` or browser,
asset, database or integration coverage. Preserve project-specific gates.

Start with fast relevant checks in the current coding environment: formatting,
lint, types, and focused tests. Here "local" means the executor's available
checkout, including a Codex Cloud workspace, not necessarily the user's PC.
Use the same project tasks as hosted CI; do not invent a parallel Makefile or
package-manager workflow when mise already owns the entry points.

Then validate the behavior actually affected. Run relevant integration, browser/
E2E, security, or container-build checks when the environment supports them.
Do not classify these as CI-only merely because they can be slow. A UI interaction
change can require browser evidence; a container change can require a build;
workflow/security changes require the applicable security task. Preserve the
required acceptance contract and report missing coverage rather than silently
reducing it to unit tests.

Use hosted runners for required independent checks, supported OS/runtime matrices,
or capabilities unavailable in the current executor. A matrix-only failure may
still be reproducible locally on the matching runtime; inspect the failure before
assuming it can only be fixed in CI. Deployment remains a separately authorized
operation, not a local validation command.

`act` is optional troubleshooting, not a required setup dependency or proof of
GitHub behavior. Its [documented limitations](https://nektosact.com/not_supported.html)
include permissions, environments, OIDC and other hosted features. Prefer direct
repository checks plus workflow linting, and verify actual event/status behavior
on GitHub when workflows change. Do not run placeholder `echo` jobs as evidence
of passing lint, tests or builds, use blanket `git add .` across unrelated edits,
or install dependencies again before every command.

Use Muse as fallback only when the executor cannot execute or lacks required
coverage. Do not duplicate a check when trusted evidence covers the exact full
commit SHA, required check contract, inputs and environment. Record the evidence
source and covered tasks; rerun after relevant changes or when evidence is stale,
incomplete or untrusted. For uncommitted work, record the base SHA and diff/tree
identity; that result cannot establish a later committed PR head's status.

Report each check as **passed**, **failed**, **skipped**, **unavailable**, or
**intentionally inapplicable**, with its command, revision, coverage, reason and
remaining blocker. Skipped or unavailable coverage is never a full PASS.
An intentionally inapplicable check needs a documented scope reason.
Local CI PASS is neither security clearance nor merge eligibility: required
GitHub checks, reviews, protection, unresolved findings and other safeguards
remain independent gates. Preserve manual-only and intentionally retired Actions;
propose workflow or settings changes separately rather than disabling gates.

PR secret scanning uses `mise run security:pr`: every commit reachable from the
event head but not its base is scanned, including merge-commit changes, then the
synthetic integration commit is scanned against its first parent. Added-then-deleted
secrets remain detectable. The event repository, immutable SHAs, fetched target,
checkout, integration parents, and unique merge base must agree before and after
scanning. Missing or shallow history, stale target refs, and mismatched checkouts
fail closed. Fork heads are verified through the integration parents, without
requiring a same-repository source branch or credentials. Use a fresh event and
checkout after a target move.

Full-depth checkout still provides ancestry for these checks; unrelated refs do
not enter the PR scan. `mise run security` and `mise run security:secrets` retain
explicit full-history/all-ref scanning. A manual `workflow_dispatch` run performs
that full scan; there is no recurring schedule. The existing core checks and
conditional workflow audits keep their context names and coverage. Security
tasks also run real temporary-Git-history regressions with the pinned scanner.

### Publish verified local checks

Use this route only when the repository's effective rules explicitly accept a
local-check publisher and the executor has authority to report the results.
Verify each repository's current rules and publisher. A local pass does not
itself create a GitHub check.

1. Inspect the PR's full head and current base, effective branch protection and
   rulesets, required context names and permitted app IDs, reviews, and unresolved
   conversations. Confirm the existing authenticated app is the permitted
   publisher without exposing its credential. For WSL Mise, compare the public
   client ID from `gh api -i user | awk 'tolower($1) == "x-oauth-client-id:" {print $2}'`
   with `gh api /apps/wsl-mise --jq .client_id`. Verify the app installation
   and checks-write access without exposing authentication material.
   If identity, access, or the required publisher cannot be verified, stop.
2. In isolated full checkouts, run the repository's applicable tasks against
   the exact head and base. For this template use `mise run ci` and `mise run
   security` at the head, and `mise run security:pr` in a verified PR integration
   checkout when applicable. Capture commands, exit codes, full SHAs, tree and integration
   identity, tool versions, coverage, and retained logs. Hash the logs with
   `sha256sum`; inspect the proposed output for secrets. Report failures and
   unavailable or skipped coverage accurately. A success requires every check
   represented by that context to have actually passed.
3. Recheck the remote head, current base, clean checkout and required contract
   before publication. A changed head, base, or relevant contract invalidates
   affected evidence; refresh the checkout and rerun it. Construct a JSON file
   for each required context with `name`, `head_sha`, `status: completed`, an
   honest `conclusion`, and an `output` describing local execution, coverage,
   limitations and log hashes. Do not include tokens or raw sensitive logs.
   The proven GitHub CLI publication route is:

   ```sh
   gh api "repos/$PROJECT_REPO/check-runs" --method POST --input "$PAYLOAD_FILE"
   ```

   This creates a check as the authenticated app; it does not run CI. Preserve
   the payload and returned check ID. If the response is uncertain, query the
   head's check runs and reconcile the app, context, SHA and output before any
   retry; do not create a duplicate blindly. Stop on a denied write.
4. Read each check back by ID and verify its app ID, exact head SHA, name,
   conclusion and output. Then recheck required contexts, current head/base,
   reviews, conversations and effective rules. Follow the
   [risk-based merge policy](git-workflow.md#risk-based-merge-policy), including
   head-matched merging and any independent review or approval. Never manufacture
   checks or bypass protection. Distinguish startup or infrastructure failures
   from executed test failures; preserve real failures even for unrequired checks.
   After a base or head change, refresh affected validation and checks.

## Recommended Muse fallback handoff

Confirm Muse covers this repository and can check out the full revision with
existing authorized access. Connector access alone does not authenticate Git.
If checkout or coverage is incomplete, record the gap. Never provision credentials
as a workaround or expose them to PR code or dependency installation.

- Use an isolated exact-SHA Git checkout, including binary assets, fixtures,
  submodules and LFS objects where required. API-reconstructed text files and
  dependency manifests overlaid on a warm `main` checkout cannot prove coverage.
- Record repository, PR, full head SHA, base/diff, check contract and version,
  commands, tool/lockfile versions, environment, timestamps, logs and coverage.
  Accept existing trusted evidence only for that exact revision and contract;
  execute missing checks through mise.
- Report every required check with the statuses above. Missing asset tests or
  other unavailable coverage blocks a full PASS; report partial results clearly.
- Cache only dependency downloads/stores keyed by OS, architecture, tool versions
  and lock/config hashes. Install frozen dependencies in the isolated checkout;
  never reuse a warm working tree or overlay manifests onto stale dependencies.
- Isolate untrusted PR execution from host credentials, production secrets and
  other repositories. Checkout credentials must not persist; keep any narrowly
  scoped reporting credential outside the test process and artifacts.
- Update one PR comment with current-head evidence and blockers; supersede stale
  results instead of appending repeated comments. Muse never merges, enables
  auto-merge, deploys, changes settings or weakens required checks. The
  executor evaluates risk and merge eligibility under the
  [risk-based Git workflow](git-workflow.md#risk-based-merge-policy); KETA is
  optional. High-risk merges need independent review and specific user approval.

Muse's aggregate **PASS / FAIL / INCOMPLETE** status must retain the per-check
outcomes above. PASS requires trusted passed evidence for every applicable
required check. FAIL means an executed check failed. INCOMPLETE means required
coverage is missing, skipped or unavailable, even if executed checks passed;
it is distinct from failed execution and never means merge ready. Any failed
checks and missing coverage must both remain visible. Recheck the full head SHA
before running and invalidate evidence if the head or check contract changes.

## Locked repository tools

The template retains mise 2026.9.17 as its compatibility minimum. See the
[active workflow](../.github/workflows/ci.yml) and
[portable workflow](../.template/ci.public.yml) for the CI pin. The lock was
generated by mise 2026.10.7 and verified with clean locked installation on the
original minimum as well. Preserve global settings; repository locked policy covers only
this config root. `setup` uses a locked install, and later task tool installs
must use committed resolutions too.

Regenerate with mise, never handwritten records: `mise lock --platform
linux-x64,linux-arm64,macos-x64,macos-arm64`. Commit `mise.lock` and any
`.mise/locks` sidecars. Linux x64 covers CI; the other entries support local
Linux and macOS. Test actual installs on supported hosts before claiming platform
execution coverage. Aqua/GitHub and core Python record artifact URLs/checksums;
PyPI/pipx requires a dependency graph sidecar. The existing uv and
Pyflakes pins are installed during base setup: uv must be available before Python
lock replay, and base setup exposes the locked Pyflakes installation on PATH
before workflow tasks run. Other backends may lock only the
top-level version. Installed tool caches are trusted without byte revalidation;
a clean install provides stronger download verification evidence.

Security tool installation uses locked versions, public unauthenticated release
endpoints and the existing mise cache. The active and portable workflows do not
pass a GitHub token to `mise run security:*`. If a public release request is
rate-limited, let setup fail and report it; do not add `MISE_GITHUB_TOKEN` or
`github.token` to a repository-defined task environment as a retry mechanism.

Consult official [mise CI guidance](https://mise.jdx.dev/continuous-integration.html),
[lock documentation](https://mise.jdx.dev/dev-tools/mise-lock.html), and
[mise documentation index](https://mise.jdx.dev/llms.txt) for implementation details.
For lint/runtime tool questions, use the publisher indexes for
[Ruff](https://docs.astral.sh/ruff/llms.txt) and
[uv](https://docs.astral.sh/uv/llms.txt).

For clean agent setup on a machine with unrelated global tools, review this
repository's config first, then use `python3 scripts/mise_project.py config ls`
and `python3 scripts/mise_project.py tasks ls` to inspect the isolated graph.
Run `python3 scripts/mise_project.py run setup`, `run ci`, or `run security` through
the same wrapper. It sets process-scoped config/trust and ignored `.repo-state`
data/cache/state paths, excludes machine-global tools and file tasks, and preserves
inherited proxy and credential handling. It drops inherited `MISE_CONFIG_FILE`,
`MISE_ENV`, and filename overrides, substitutes empty global/system config, and
limits parent discovery to the project root. Explicit CLI environment selection
and project-local config remain available; inspect the loaded graph before
installation. This is config isolation, not a sandbox for arbitrary task code or
all possible host environment overrides. It never rewrites global config. CI
runners have clean global state and use ordinary repository mise tasks.

The generated lock has no macOS x64 artifacts for optional hk and gh-issue-sync:
the pinned upstream releases do not provide those artifacts. Core checks and
security tools have entries for all four requested platforms; optional tasks on
unsupported hosts must report unavailable rather than resolve around the lock.

### Execute and interpret the repository checks

Prerequisites: reviewed checkout/config, an installed compatible mise binary,
Python for the wrapper, network access for missing official tools, and existing
GitHub access only for commands that need it. The clean-agent entry point is:

```sh
python3 scripts/mise_project.py config ls
python3 scripts/mise_project.py tasks ls
python3 scripts/mise_project.py run setup
```

The first two reads must show the intended project files/tool graph and task
names, with no unrelated machine declarations. `setup` installs missing tools
and may write ignored local tool/cache state; it is not a read-only inspection.
Expect exit `0` and valid configuration/task/integrity messages. On nonzero, stop
and inspect trust, lock/platform coverage, access or validation errors; never
substitute unlocked installation or broaden trust to make it pass.
After an authorized pin change, regenerate using the lock command in this section,
review `git diff -- mise.toml mise.lock .mise/locks`, and run the existing `ci` and
`security` tasks through the same wrapper. Ordinary clean CI can invoke these
mise tasks directly. Their success is exit `0`; failure, skipped coverage and
unavailable app checks must be recorded on the exact revision. Setup/install
success proves reproducibility within covered inputs, not bootstrap freshness.

For any recipe using `mise`, the isolated equivalent is
`python3 scripts/mise_project.py` followed by the same arguments. Use that route
consistently for setup, initialization, freshness and validation on a machine
with unrelated global config; switching back to an ordinary mise invocation can
load that config again. The wrapper does not modify the shell or global settings.
