# Bootstrap freshness check

At setup use the [full bootstrap review](#execute-the-full-bootstrap-review)
once the scaffold identifies the inputs, before building the application.
It includes the ordinary inventory. Reserve `deps:freshness` for later
maintenance instead of running both reports on the same checkout.
Review the timestamped report, select compatible updates deliberately, regenerate
the existing lockfile with its owner, and run the real project checks. Rerun after
updating; keep concise evidence in the setup issue or PR. This task never installs,
rewrites requests, or upgrades dependencies. Do not add it to frozen CI installs:
normal CI validates reproducibility; live registry checks require network access.

The adapter is one input to the [required freshness gate](dependency-freshness.md#required-new-project-freshness-gate),
not a complete inventory of every tool or ecosystem. Separately inspect inputs
outside its scope, including the minimum/workflow-pinned mise binary,
GitHub Action/reusable-workflow pins, container
images, and copied component/skill revisions. Its compatible-major result does
not discharge the new-project requirement to review newer stable major releases.
Use native inventories and official upstream checks for uncovered inputs, and
record unresolved coverage before declaring setup complete.

Complete bundled skills can include manifests for optional external tools, such
as Fluid's browser audit. The adapter recognizes them only after verifying the
entire pinned upstream skill tree. It reports each under
`bundled_skill_runtime_inputs` as `runtime-not-audited`, not as an installed
application dependency. This does not establish freshness or security of any
installed tool runtime: review that separately before use and in bootstrap
completion evidence. Changed or unlisted nested manifests still fail closed.
Never edit a bundled skill or install its dependencies just to clear this report.

The initial adapter inventories root `mise.toml` tools, including task/template
pins, root npm v2/v3 lockfiles, and root pnpm/aube lockfiles through the
project-pinned `aube list --json --depth 0 --lockfile-only` inventory. Exactly one lockfile owner
is required; no conversion or competing lockfile is created. Direct dependencies
are queried through npm registry metadata with its native range semantics. npm queries use
its configured registry and `--prefer-online`; mise queries bypass its versions
host with an expired remote cache. Every row records the selected request/lock
version, current eligible release, latest available release, and the check time.
The tool's source can omit release dates; the report does not claim release-age
verification. npm includes the eligible release's published time.

Default eligibility stays within the selected stable major, the selected minor
for pre-1.0 packages, and the selected Python runtime minor. An exact npm pin is
compared with its compatible caret range so exact pins cannot silently hide drift;
other npm ranges remain constraints. These are conservative candidate boundaries,
not proof of API compatibility, engine support, peer compatibility, or vendor
support. Review release notes and actual runtime/SDK constraints before applying
updates. Breaking majors are visible as `latest` and require manual planning.

A project's optional `dependency-freshness.json` records tighter numeric tool
prefixes and justified holds. For example:

```json
{
  "tool_constraints": {
    "mise:node": {
      "prefix": "24",
      "reason": "Supported deployment runtime",
      "owner": "runtime maintainer",
      "review_on": "2026-10-20"
    }
  },
  "holds": {
    "npm:react": {
      "selected": "19.0.0",
      "reason": "Chosen Expo SDK requires this version; see setup issue",
      "owner": "mobile maintainer",
      "review_on": "2026-10-20"
    }
  }
}
```

Replace example dates and versions with the actual decision. Holds bind to the
selected version and expire on the review date. Unknown dependencies, missing
owners/reasons, expired dates, and changed versions fail the check. Holds preserve
ordinary update visibility and cannot suppress security findings. Tool constraints
must identify an actually declared tool; require a reason, owner, and future
review date. Use a hold for a deferred eligible update.

Exit `0` means current or explicitly held **within this adapter's declared scope**;
exit `1` means available updates, deprecation, or npm vulnerability findings need
review; exit `2` means incomplete, unsupported, failed source queries, or invalid
holds. Network errors and unsupported lockfiles never become a clean result.
Security uses `npm audit --package-lock-only --json` for npm lockfiles, or native
`aube audit --json --audit-level info` for pnpm/aube lockfiles, separately from ordinary updates.
Both include transitive lockfile dependencies. No audit fix is applied.
Tool/vendor advisory review remains manual and is explicitly reported.

Yarn, Bun, workspaces, nested manifests, alternate mise configs, complex
tool declarations, overrides, and non-npm application ecosystems need their native
inventory/security adapter. This checker does not create a competing npm lockfile
or replace the chosen package manager. If the project needs one of these, implement
and validate the native adapter before declaring its bootstrap review complete;
record blocked coverage explicitly. CI and hosted Renovate still need their own
checks and verified app access.

References: [mise remote versions](https://mise.jdx.dev/cli/ls-remote.html),
[mise cache lifetime](https://mise.jdx.dev/configuration/settings.html#fetch_remote_versions_cache),
[npm registry queries](https://docs.npmjs.com/cli/v11/commands/npm-view/), and
[npm audit](https://docs.npmjs.com/cli/v11/commands/npm-audit/),
[aube lockfiles](https://aube.sh/package-manager/lockfiles.html), and
[aube audit](https://aube.sh/cli/audit.html).

## Execute the full bootstrap review

Prerequisites: reviewed project config, working mise and Python setup, approved
network access, and authenticated `gh` with read access to the actual upstreams.
Use the [isolated project wrapper](environments.md#locked-repository-tools) when
machine-global tools/config are present. A GitHub-capable connector can perform
these same documented REST reads using its exposed schema; there is no universal
MCP command. Missing tools/access mean unavailable coverage, not a completed gate.

Read-only inspection:

```sh
python3 scripts/mise_project.py run deps:bootstrap -- --output .repo-state/bootstrap-freshness.json
```

The task queries live unconstrained tool releases through the existing adapter,
queries `GET /repos/jdx/mise/releases/latest`, inventories workflow `uses` lines
and CI mise version inputs, and lists project-local copied skill locations. Portable
workflow references are marked inactive; inspect them separately from active CI.
Exit `1` is expected when inspection succeeds: compatibility and completion
review remain mandatory even when ordinary `deps:freshness` returned `0`.
Exit `2` means a query or covered inventory failed; inspect `errors` and repair
access or add the selected ecosystem's native adapter before proceeding.
It never returns bootstrap completion or updates pins, files, settings or skills.
Generated projects must evaluate their own supported inputs; template tooling
pins are not application runtime choices.

Inspect `latest_release_lines` against `selected` and `current_eligible`, and
`mise_runtime.latest_stable` against both `minimum` and `ci_mise_versions`.
For an additional installed-tool comparison beyond configured release lines:

```sh
python3 scripts/mise_project.py outdated --local --bump --json
```

This is read-only and returns JSON candidates, not validated compatibility.
It omits task tools that have not been installed; use the bootstrap report for
all declared task/template tools. Do not run `upgrade --bump` automatically.
Review official support schedules, platform/engine constraints, release notes
and advisories for every newer release line before choosing it or documenting
an older supported line. A release listing alone cannot establish support.

For each upstream Action or reusable workflow listed in `workflow_references`,
set `UPSTREAM` from its actual `owner/repo` and `PINNED_REF` from the referenced
SHA/tag. Paths within a repository do not belong in `UPSTREAM`:

```sh
gh api "repos/$UPSTREAM/releases/latest" --jq '{tag: .tag_name, published: .published_at, url: .html_url}'
gh api "repos/$UPSTREAM/commits/$PINNED_REF" --jq '{sha: .sha, date: .commit.committer.date}'
# Set RELEASE_TAG from the inspected stable release, never a guessed version.
gh api "repos/$UPSTREAM/commits/$RELEASE_TAG" --jq .sha
```

Exit `0` must produce the expected release/commit fields. Compare full SHAs,
review the candidate's action runtime, inputs and permissions, then retain an
immutable approved SHA with its version comment. A 404 can mean no releases or
missing private access; inspect the repository and its official release policy,
not an assumed absence. For a reusable-workflow catalog without releases, inspect
its documented supported branch and revision with the commits endpoint, then
review changes from the recorded catalog SHA. Local `uses: ./...`, Docker refs,
multiline/dynamic references and unsupported version inputs require inspection
of the actual YAML/source; the helper is an inventory aid, not a YAML evaluator.

For the selected application lock owner, use the adapter's native lock inventory
and audit described above. Registry metadata inspection does not switch owners:

```sh
# Set PACKAGE to an actual direct dependency from the selected app manifest.
npm view "$PACKAGE" version engines peerDependencies deprecated --json --prefer-online
```

Expect the current default-tag version and declared engine/peer/deprecation
metadata, or a nonzero source failure. Confirm the publisher's stable tag and
release/support policy; `latest` need not mean compatible. Inspect every direct
application/development dependency and resolved transitive audit findings, not
only a representative package. Preserve the selected npm or pnpm/aube lock owner.
For npm, an authorized compatible change uses `npm install "$PACKAGE@$CANDIDATE"`
(`--save-dev` for a development dependency); for an adopted aube project use its
existing `aube add` task/command and matching development scope. Review the
manifest/lock diff and rerun the adapter and actual app checks. These are mutating
updates and require the dependency task's authority and compatibility decision.
Other application ecosystems require a validated native route; do not introduce
npm, an alternate lockfile, or speculative app tasks to get a green report.

For copied skills, follow [source and metadata checks](skills.md#inspect-copied-guidance-and-invocation).
A current installer/package version does not prove copied source is current.

After approved selections, edit their existing canonical declarations, preserve
scopes, and run the [locked setup and validation](environments.md#locked-repository-tools)
after generating the lock with mise. Never handwrite resolution records or repeat
project version pins in install commands. Updating Actions, skill copies or
application locks uses their own reviewed sources/owners, not `mise lock`.

Record completion decisions in the setup issue/PR or ignored
`.repo-state/bootstrap-decisions.json`, using actual values:

```json
{
  "checked_at": "actual UTC timestamp",
  "revision": "full reviewed Git SHA",
  "inputs": [
    {
      "id": "actual runtime/tool/action/dependency/skill",
      "source": "verified upstream URL or API evidence",
      "selected": "actual selected version or SHA",
      "latest_stable": "actual candidate version or SHA",
      "decision": "adopt, justified-hold, or unavailable",
      "reason": "compatibility/support evidence",
      "owner": "accountable owner",
      "review_on": "future date for every hold"
    }
  ],
  "template_source": "repository, full source SHA, template version and snapshot verification",
  "ci_trigger_choice": "selected events and reason; preserve PR/manual unless deliberately changed",
  "hook_strategy": "manual checks or reviewed project-local hooks; observed owner",
  "guidance": "project scope, adapted root/map, skill metadata and host-discovery evidence",
  "validation": "exact revision, actual commands, outcomes and limitations",
  "remaining_coverage": []
}
```

Inspect with `mise exec -- python -m json.tool .repo-state/bootstrap-decisions.json`.
Exit `0` checks JSON syntax only. A reviewer must reconcile every applicable input
with the live evidence, support/compatibility choices, expiring holds, hooks,
actual guidance and checks. Unavailable required coverage keeps setup incomplete.
This record, bootstrap inspection and setup authorization do not authorize merge,
force push, deployment or settings changes.
