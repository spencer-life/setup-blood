# Configure each generated repository

Files are copied by GitHub templates; settings and installed-app access are not.
Confirm the new canonical `OWNER/REPO` and visibility before applying settings.
Local initialization defaults to a preview and writes only reviewed template
files with `--apply`. It refuses changed template files rather than overwriting
work. Run it immediately after cloning, before customizing those files.
For repositories without a remote, follow [local setup](local-projects.md).
Initialization is mechanical; follow [project adaptation](project-adaptation.md)
to tailor generated-project guidance and affected checks before setup is complete.

## Visibility and CI

The template uses a local, change-aware CI workflow for all repository owners and
visibilities. Private repositories under `spencer-life` can use the Renovate
preset from `spencer-life/github-workflows` when catalog access permits it.
Public repositories cannot access that private catalog. Initialize them with
`--visibility public` to install the portable local CI and public Renovate config.
Private repositories belonging to another owner should use the public Renovate
variant if catalog access is unavailable; copy it intentionally and record
the choice in the project docs. Never change catalog visibility as a workaround.

Both CI variants originate from reviewed catalog commit
`d57e457e327c7bae7d36adda3ecaa27fe9e6cab2`, with change routing owned by this
template. See the [active workflow](../.github/workflows/ci.yml) and
[portable workflow](../.template/ci.public.yml) for current action and mise pins.
The repository compatibility minimum remains `2026.9.17`.
The repository integrity check keeps both workflow bodies identical before
initialization, allowing the portable workflow's catalog provenance comment.
Initialized projects may customize their workflows independently.
Review newer source before updating pins. Actions are SHA-pinned,
checkout does not persist credentials, and checks use `pull_request`, not
`pull_request_target`. No release or deployment workflow is included.

### Select checks by changed files

`scripts/ci_scope.py` classifies the full PR diff, including deleted and renamed
paths. Root Markdown files and Markdown under `docs/` qualify for docs-only
validation. Other paths run full CI. Manual runs, missing diff context, and empty
diffs run all checks.

| Change | Checks and runner allocation |
| --- | --- |
| Documentation only | `core / ci`: Markdown lint, template integrity, and committed-secret scan on one runner |
| Code/configuration or unknown paths | `core / ci`: full `mise run ci` and committed-secret scan on one runner |
| Workflow/security inputs | Core checks plus `security / security`: actionlint and zizmor on a second runner |

The secret scan always runs in core. The workflow-audit job reports skipped when
irrelevant and allocates no runner; core failures still block merging. Keep both
required check names. GitHub [accepts conditionally skipped jobs](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks#handling-skipped-but-required-checks).
When adapting the project, update scope classification for new validation inputs;
keep unknown paths conservative. CI uses `security:workflows` to avoid repeating
the secret scan; local `mise run security` retains the complete audit.

## Right-size CI for the generated project

Keep check logic in repository scripts/mise tasks so local Codex, Codex Cloud,
and hosted runners execute the same contract. Split workflows when triggers,
permissions or lifecycle differ, such as deployment versus PR validation; do not
create a separate runner merely for every lint or formatting command.

Use only the runtime/OS matrix the product supports. Add coverage for meaningful
compatibility risk and measure job duration before expanding parallelism.
Run inexpensive blocking checks before expensive dependent work when practical.
Keep explicit timeouts and cancel superseded PR validation; do not apply that
cancellation policy blindly to production deployments.

Cache verified tool installations or the package manager's download/store data
with appropriate OS, architecture, version and lock/config keys. Do not cache
`node_modules` for a clean install that replaces it. Never cache credentials or
trust PR-produced caches in privileged deployment contexts without isolation.

Keep required workflows present for every applicable PR. Route lighter work
inside the workflow rather than filtering away a required status for docs-only
changes. Keep unknown changed paths conservative. Schedule costly supplemental
checks only when that does not remove a necessary pre-merge acceptance gate.
Use `$GITHUB_OUTPUT` for step outputs and concise job summaries/artifacts for
results; PR comments and third-party coverage uploads are optional integrations
with their own permissions, not mandatory starter dependencies.

For actual deployment projects, consider protected environments and short-lived
OIDC authentication where the provider supports them. Configure trust, token
permissions and approvals only within explicit authority; the neutral template
must not create cloud credentials, deployment access or production workflows.

Review current official releases and compatibility when selecting Actions; use
reviewed immutable SHAs, not version tags copied from an old example.
See [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
[outputs and summaries](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands),
[dependency caching](https://github.com/actions/setup-node#caching-global-packages-data),
and [OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows).

## Settings

Apply these defaults using GitHub settings or approved `gh`/API operations.
Capture the current relevant settings before changes, apply one logical mutation,
and read them back. Store rollback snapshots outside committed files, such as
ignored `.repo-state/`.

- Default branch `main`; Issues enabled; wiki disabled unless the project needs it.
- Squash merge enabled; merge commits and rebase merge disabled; delete merged
  branches enabled. Enable repository-level `Allow auto-merge` after meaningful
  required PR checks/protection are configured and verified. This permits
  per-PR auto-merge only; it does not automatically schedule every PR.
  Never enable it as a substitute for missing merge checks.
- Actions default token permissions read-only; workflows cannot approve PRs.
- Protect `main` after a real PR has passed: require its observed core and security
  check names from the expected GitHub Actions source, require resolved review
  conversations, and block force pushes/deletion. Apply to admins when supported.
- Require branch-level human approvals only where the repository's risk model
  needs them and an actual reviewer is available; do not create a solo-project
  rule that blocks routine auto-merge. Preserve any existing requirements
  and use independent review plus specific user approval for high-risk PRs.
  Avoid bypass actors.

Observe exact successful check names and app source on a real PR before making
them required. Reusable workflow jobs can have composed check names. A manually
dispatched workflow is useful validation but is not proof of PR behavior. Feature
availability varies with account/plan and visibility; report unsupported controls
instead of claiming they are enabled. If enabling a merge queue later, add and
verify `merge_group` support first.

CI deliberately runs for PRs targeting any branch so upper stack layers receive
checks too. Avoid branch/path filters on required workflows. If using native
stacked PRs, verify both a bottom and an upper layer; see [the Git workflow](git-workflow.md).

## Dependencies and security

Verify that the Renovate app is installed and can access this specific repository.
The private config inherits the workflow catalog preset; its final package rule
disables all inherited automerge choices. The public config uses public presets
and never references the private catalog. Review bot PRs until project safeguards
and deliberate automerge authority are established. A config file alone does not
prove the bot can run. Do not also enable Dependabot version-update PRs for the
same dependencies.

Enable available dependency vulnerability alerts. Add CodeQL or dependency review
when supported by the stack and plan. Choose a license per project. Replace
`SECURITY.md` with the actual reporting route and supported versions; public
projects can enable and verify private vulnerability reporting first.

For credential-dependent CI, follow [Proton Pass integration](secrets.md). Add a
separate scoped token through GitHub secrets only when an actual consumer exists.

## Finish initialization

Update the project README and stack checks, create or reuse the setup issue,
initialize issue-sync from the new remote if useful, and configure the environment.
Check that Issues and the intended GitHub tools are available. Open a small real
PR, observe successful checks, configure protection, and verify the final settings.
Only designate the foundation repository itself as a template; generated product
repositories normally remain ordinary repositories.

References: [GitHub templates](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template),
[workflow reuse access](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations),
[secure Actions](https://docs.github.com/en/actions/reference/security/secure-use),
and [required checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks).

## Local evidence and hosted safeguards

Executor-owned validation and Muse fallback follow the environment guidance.
Local evidence does not replace a required GitHub check or its expected app
source. Preserve existing check names, workflows and protection; proposing a
status-publishing bridge or reduced hosted execution is a separate phase requiring
review of exact-SHA attestation, trust boundaries and failure behavior.
Do not disable required workflows based on local PASS or an arbitrary PR comment.

Inspect the effective Renovate configuration as well as app access: the shared
catalog preset enables some dependency-bot automerge rules, while the template
overrides them off. Native per-PR auto-merge of an individually inspected,
eligible routine PR is separate from blanket Renovate package-rule automerge.
Flag inherited/effective discrepancies for review; do not silently change bot
configuration or repository settings as part of a documentation refresh.
Apply the [risk-based merge policy](git-workflow.md#risk-based-merge-policy)
before relying on bot-proposed changes.

For GitHub behavior not covered here, select relevant documentation from the
[official GitHub index](https://docs.github.com/llms.txt).

## Inspect CI events and hosted state

Prerequisites: verified `PROJECT_REPO`, existing read access and actual workflow
files. Inspect configured triggers and a real PR using these reads:

```sh
rg -n 'on:|pull_request:|workflow_dispatch:|push:|merge_group:' .github/workflows
gh api "repos/$PROJECT_REPO" --jq '{name: .full_name, default_branch: .default_branch, private: .private, issues: .has_issues}'
gh api "repos/$PROJECT_REPO/actions/permissions/workflow" --jq '{permissions: .default_workflow_permissions, can_approve: .can_approve_pull_request_reviews}'
```

Expect matching source lines and repository/permission fields on exit `0`;
inspect YAML itself because textual matches do not evaluate event semantics.
The template adopts PR/manual triggers. Record the generated project's chosen
trigger set and rationale in bootstrap evidence; adding main-push CI is a conscious
workflow change, not an implied setup step. Preserve required checks and least
privilege. GitHub permission lookup may require repository administration read
access; a 403/404 is unavailable evidence, not authority to create credentials or
change settings. Use the actual supported API/connector/browser read when CLI
access is missing. For real current-head PR/check evidence, use the canonical
[PR commands](git-workflow.md#ordinary-pr-commands-and-current-head-evidence).
