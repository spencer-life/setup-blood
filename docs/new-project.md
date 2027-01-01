# Create and initialize a hosted project

Start at the first unfinished step. Reuse evidence for the same revision and
inputs. Keep one setup issue and one PR for related setup changes.

| Target state | Next action |
| --- | --- |
| No repository yet | Verify the destination and [generate once](#create-and-initialize-with-the-cli). |
| Repository exists | [Verify identity](#verify-and-initialize-the-target) and resume the owning checkout. |
| Matching initialized metadata | Skip initialization. Review [project adaptation](project-adaptation.md) and any gaps in setup evidence. |
| Setup already complete | Use the project's own instructions. Skip the template recipe. |

Use this recipe to create a repository from the default branch of
`spencer-life/project-template`. Confirm the owner, name, visibility, and
destination before creating anything. Default to owner `spencer-life` and
private visibility unless the user specifies otherwise. Do not guess a missing
name or replace an existing repository. For local work, keep permanent checkouts
outside `playground`. In Codex Cloud, clone into an unused directory inside the
provided workspace and preserve the platform checkout and its internal remotes.

If an authorized task already generated the target repository, skip repository
creation and template generation. Set `PROJECT_OWNER`, `PROJECT_NAME`,
`PROJECT_REPO`, and `PROJECT_DIR` using the confirmed values in [the CLI setup](#create-and-initialize-with-the-cli).
Use its checkout only if its origin resolves to the target; otherwise run
`gh repo clone "$PROJECT_REPO" "$PROJECT_DIR"` to clone the existing repository
to the configured destination. For Codex Cloud, that destination must be an unused
child of the provided workspace. Leave the platform checkout and its remotes
untouched. Then `cd "$PROJECT_DIR"` and continue at [Verify and initialize
the target](#verify-and-initialize-the-target).

## Choose an available operation

Check available tools and schemas, not the product label. With shell and
authenticated GitHub CLI, use the sequence below. A GitHub connector can inspect
the template and default branch. It can create a repo only if an exposed
operation supports GitHub's template-generation endpoint and fields:
`POST /repos/spencer-life/project-template/generate` with `owner`, `name`,
`private`, and `include_all_branches: false`. Read-only `get_repo` or
`fetch_file` operations cannot create it. Otherwise use an authorized shell or
GitHub's **Use this template** browser flow. If neither is available, ask only
for missing access or hand off the
[template-generation page](https://github.com/spencer-life/project-template/generate).

A private-repository 404 can reflect missing access. Verify the account and app
grant before treating a target as absent. Keep working CLI credentials; request
only missing repository access, and do not create a token or change visibility.

## Create and initialize with the CLI

Set the confirmed owner, name, and absolute destination. The defaults are
`spencer-life` and private.

```sh
PROJECT_OWNER=spencer-life
PROJECT_NAME=my-project
PROJECT_REPO="$PROJECT_OWNER/$PROJECT_NAME"
PROJECT_DIR="$HOME/dev/github/$PROJECT_OWNER/$PROJECT_NAME"
```

In Codex Cloud, set `PROJECT_DIR` to an unused child directory inside its
provided workspace. Leave the platform checkout and all its remotes in place.

Before generation, read the template's actual default branch and full head:

```sh
TEMPLATE_BRANCH=$(gh api repos/spencer-life/project-template --jq .default_branch)
TEMPLATE_SOURCE_SHA=$(gh api "repos/spencer-life/project-template/commits/$TEMPLATE_BRANCH" --jq .sha)
```

Record these successful read results, template version, check time and reviewed
source files in setup evidence. After generation, repeat the head query; if it
moved, inspect the generated snapshot and reconcile its source before claiming
exact provenance. Template generation uses the current default branch, not an
arbitrary pinned ref, and a new repository's initial commit is not the source SHA.
For a repository already generated elsewhere, recover actual creation/source
evidence or record provenance unavailable; do not infer it from today's head.

For a genuinely new repository, run `gh repo view "$PROJECT_REPO"` before
creation. If it exists, stop. If lookup fails, verify authentication and access;
a generic error or 404 does not prove the name is free. After confirming absence,
create and clone to the exact path:

```sh
gh repo create "$PROJECT_REPO" --private --template spencer-life/project-template
gh repo clone "$PROJECT_REPO" "$PROJECT_DIR"
cd "$PROJECT_DIR"
```

For a public target, use `--public` and later `--visibility public` in both
initializer commands. Do not add `--source`, a README, a license, or
`--include-all-branches`; avoid ambiguous clone paths. Inspect partial creation
instead of retrying blindly. Private repos outside `spencer-life` may need the
public Renovate preset; see [repository setup](repository-setup.md) without
changing visibility to get catalog access.

Use the fresh clone as the target checkout; do not retarget or remove any
platform-provided origin or internal remotes.

## Verify and initialize the target

From the target directory, confirm the checkout root, origin, repository identity,
and default branch:

```sh
git rev-parse --show-toplevel
git status --short --branch
git worktree list --porcelain
git remote get-url origin
gh repo view "$PROJECT_REPO" --json nameWithOwner,url,defaultBranchRef
```

Confirm the origin and identity match the target. Follow [repository
setup](repository-setup.md) to make `main` the default before PRs or branch
protection if needed.

Confirm `.template/metadata.json` identifies `spencer-life/project-template`
and the expected template version. If `initialized` is `false`, `project` and
`visibility` should be null. If it is `true`, confirm the recorded project and
visibility match the target. Stop if metadata is invalid or identifies another
project.

Create or reuse a setup issue using [the issue
workflow](issues.md). Check for an existing setup PR and local or remote
`chore/initialize-project` branch. Resume the verified branch in its own
worktree. For a fresh target, fetch the verified origin, confirm a clean
checkout and use `git switch --no-track -c chore/initialize-project origin/main`.
If unrelated changes are present, follow the [Git workflow](git-workflow.md)
to isolate setup. Preserve the original index, branch and worktree.
Review `mise.toml` and the initializer, then use the [isolated setup recipe](environments.md#execute-and-interpret-the-repository-checks).

Complete that shared preparation for either metadata state. If the metadata
already records this target as initialized, skip only the preview and apply
commands below, then continue with the checks that follow.

Preview with the exact target name and visibility:

```sh
python3 scripts/mise_project.py run project:init -- --name "$PROJECT_NAME" --visibility private
```

Review the allowlisted plan and apply it with the same values plus `--apply`:

```sh
python3 scripts/mise_project.py run project:init -- --name "$PROJECT_NAME" --visibility private --apply
```

Routine plan review needs no second approval when setup is authorized. Do not
customize the application before initialization. Once apply is complete—or when
resuming a matching initialized project—follow [project adaptation](project-adaptation.md)
to review remaining template defaults and tailor project guidance and affected
checks before setup is complete. The initialized flag records mechanical state,
not finished project guidance; preserve valid existing project decisions.
After stack selection and any scaffold needed to identify the actual inputs,
complete the [bootstrap review](dependency-freshness-check.md#execute-the-full-bootstrap-review)
before building out the application, not merely before its first commit. Review
compatible updates, advisories and owned, dated holds; a scaffold tagged `latest`
can still select older dependencies. If required coverage is unavailable, record
the blocker and continue independent setup work rather than claiming completion
or proceeding with broader application implementation.
Reuse that same setup environment for validation after adaptation. Run
`python3 scripts/mise_project.py run ci` and `python3 scripts/mise_project.py run security`.
Inspect `git status --short --branch` and stage only the planned
initializer files and metadata plus reviewed adaptation files. Follow the [Git
workflow](git-workflow.md) for PR, checks, review, and merge. Configure settings
from [repository setup](repository-setup.md) using check names observed on a
real PR; do not claim settings or app access based only on files.

With GitHub access but no shell, create only if an exposed operation supports
it. Track the setup issue. Use available file tools to prepare reviewed guidance
patches when practical, but do not apply managed-file edits before mechanical
initialization. Hand off mechanical initialization, remaining adaptation, and
unavailable checks to Codex execution or Cloud. Do not reimplement the initializer.
Run checks supported by available tools, report unavailable checks, and do not claim
setup is complete before guidance and validation are addressed. Publish Cloud
separately using [environment setup](environments.md); personal skills and
credentials do not copy. Record the URL, visibility, init commit, checks,
settings, and app access. For local-only work, follow
[local setup](local-projects.md); it creates no remote.

References: [GitHub CLI](https://cli.github.com/manual/gh_repo_create),
[template-generation API](https://docs.github.com/en/rest/repos/repos#create-a-repository-using-a-template),
and [reviewing installed apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps).

Expect exit `0` and the verified identity. Resolve mismatches, staged edits to
setup files or access failures before applying. A repeat should report no changes.
