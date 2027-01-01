# Start a local-only project

Use a local checkout of the template as the source. Copy its tracked files into
a fresh directory; Git archive excludes Git history, ignored issue caches, and
machine state. Review the configuration before trusting or executing it.

From the template checkout, use Bash with a fresh destination. Run the block
in a separate shell so a failure stops before any later step.

```bash
set -euo pipefail
TEMPLATE_SOURCE_SHA=$(git rev-parse --verify 'main^{commit}')
mkdir ../my-project
git archive "$TEMPLATE_SOURCE_SHA" | tar -x -C ../my-project
cd ../my-project
git init -b main
python3 scripts/mise_project.py run setup
python3 scripts/mise_project.py run project:init -- --name my-project --visibility local
python3 scripts/mise_project.py run project:init -- --name my-project --visibility local --apply
```

These commands create and mechanically initialize the identity; they do not
choose or describe the product. Before application implementation, create the
owning [local work item](work/README.md), review the project configuration, and
confirm setup succeeded. Follow
[project adaptation](project-adaptation.md) to tailor guidance and supported
application checks. After selecting the stack, complete the
[bootstrap review](dependency-freshness-check.md#execute-the-full-bootstrap-review)
for the actual inputs before building the application. A selected scaffold or
minimal setup needed to identify those inputs may precede the review; it is not
the completed application. If the request is
only for a foundation or product choices remain open, record that boundary and
leave those choices undecided and review the inputs actually present. Resolve
applicable updates, advisories and owned, dated holds; if required coverage is
unavailable, record the blocker and continue independent setup work rather than
claiming completion or building out the application. Run `python3 scripts/mise_project.py run ci` and other
affected checks before the first commit; do not add assumed tools or tests.

Return to the new repository root. Review the untracked files and ignored
outputs before staging the initial snapshot. Exclude credentials, caches and
unrelated files. Inspect the index before committing.

```sh
git status --short --branch --untracked-files=all
git ls-files --others --ignored --exclude-standard
git add --dry-run -- .
```

Compare with the source inventory from `git ls-tree -r --name-only "$TEMPLATE_SOURCE_SHA"`
in the **source** checkout. Account for intentional removals. Global ignores
can hide tracked template files such as `scripts/secret_scope.py` when the
archive becomes a new repository. Stage any such verified source files by
exact path. Never force-add the entire tree.

```sh
git add -- .
git diff --cached --stat
git diff --cached --check
```

Commit the reviewed snapshot with `git commit -m "Initialize my-project"`.

After the first commit, run `python3 scripts/mise_project.py run security` to audit the local Git history.

Use a new destination directory. Do not clone the template's `.git` directory,
carry over its remote, or reuse its ignored `.issues/` configuration. The local
initializer requires the new Git repository's root and no configured remotes.
Its default preview writes nothing; `--apply` updates reviewed files, records
`local:my-project` identity, and removes active GitHub workflow/Renovate files.
It preserves the portable examples under `.template/` for future publication.
Repeated initialization for the same project is safe.

GitHub access is unnecessary. Tool installation may require network access;
already-installed tools can be used offline. The same mise validation tasks work
locally. The security task audits any existing workflows and the portable example,
and scans local Git history after the first commit.

## Track work and finish it

Use versioned Markdown work items under `docs/work/`; see [the issue workflow](issues.md).
Keep `.issues/` for the GitHub mirror in hosted projects. Local work items are
ordinary files that travel with commits and backups, and require no sync skill.

Use focused branches, coherent commits, and applicable checks. Merge completed
local branches into `main` after validation within the user's authority. Record
the delivered commit and validation in the work item, then perform the safe
cleanup described in [the Git workflow](git-workflow.md). For local stacks, the extension
supports local branch creation and `rebase --no-trunk`; publishing/syncing requires
a remote.

Renovate operates on hosted repositories. Review local dependency/tool updates
regularly using the stack's native tools and mise, then validate and commit the
manifest and lockfile together. The template does not create background timers.

## Publish later

Before adding a GitHub remote, intentionally convert the project to hosted mode:

1. Create the intended GitHub repository using existing authorization.
2. Restore `.github/workflows/ci.yml` and `renovate.json` from the reviewed template.
   For public projects, use the local `.template/ci.public.yml` and
   `.template/renovate.public.json` variants; the private Renovate preset requires access.
3. Update `.template/metadata.json`: keep `initialized: true`, set `project` to
   the actual `OWNER/REPO`, and set `visibility` to `private` or `public`.
4. Add the correct remote and follow [repository setup](repository-setup.md),
   including a real validation PR and verified branch protection.
5. Publish work items as GitHub issues within authority and record their links.
   GitHub becomes the shared issue state; preserve useful local history rather
   than maintaining two independently edited boards.

Hosting conversion is explicit; the initializer refuses a different identity
or mode rather than silently changing an initialized project.

Initializer preview/apply must exit `0` with the exact target identity and
allowlisted plan; a nonzero result blocks setup and requires reconciling the
reported origin, metadata, file edits or access. Repeated initialization must
report no changes. Complete the [full bootstrap review](dependency-freshness-check.md#execute-the-full-bootstrap-review)
and guidance/hook checks before calling setup complete; successful installation
or constrained-line freshness alone does not establish readiness.

Record `TEMPLATE_SOURCE_SHA`, source repository, template version and check time
in bootstrap evidence before leaving the source checkout. The archive above uses
that exact SHA, preserving provenance even if the source branch later moves.
