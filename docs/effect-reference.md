# Optional Effect source reference

Use this only when the official, version-matched documentation and focused
examples or tests do not answer a specific question about Effect's upstream
implementation. For ordinary adoption, see [Effect guidance](effect.md); import
the published `effect` package in application code.

## Add the optional reference task

After adopting Effect, a project may add this manual task to record the installed
release's matching upstream source under `repos/effect`. It reads the installed
version from the owning package, verifies the fetched tag's package version, and
adds or updates a squashed Git subtree. It downloads upstream source and changes
Git history, so review its effects and invoke it explicitly. It is not part of
setup or CI. In a workspace, set `dir` to the package that declares Effect.
Re-running the same version is a no-op; rerun after an intentional dependency
update.

```toml
[tasks."effect:reference"]
description = "Mirror the installed Effect release for read-only reference"
# In a workspace, set this to the owning package, for example:
# dir = "apps/web"
run = '''
set -eu
installed="$(node -p "require('effect/package.json').version")"
repo_root="$(git rev-parse --show-toplevel)"
cd "$repo_root"
if test -n "$(git status --porcelain)"; then
  echo "Effect reference requires a clean worktree" >&2
  exit 1
fi
if test -f repos/effect/packages/effect/package.json; then
  current="$(node -p "require('./repos/effect/packages/effect/package.json').version")"
  if test "$current" = "$installed"; then
    echo "Effect $installed already referenced"
    exit 0
  fi
fi
url=https://github.com/Effect-TS/effect.git
git fetch --no-tags "$url" "refs/tags/effect@$installed"
source="$(git rev-parse 'FETCH_HEAD^{commit}')"
source_version="$(
  git show "$source:packages/effect/package.json" |
    node -p 'JSON.parse(require("node:fs").readFileSync(0, "utf8")).version'
)"
if test "$source_version" != "$installed"; then
  echo "Installed Effect $installed does not match upstream $source_version" >&2
  exit 1
fi
if test -d repos/effect; then
  git subtree --quiet merge --prefix=repos/effect "$source" --squash \
    >/dev/null
else
  git subtree --quiet add --prefix=repos/effect "$source" --squash \
    >/dev/null
fi
'''
```

Keep the worktree clean before running the task. Before adding the mirror, exclude
`repos/effect` from application workspace membership, typecheck, lint, and test
discovery, while retaining repository security and license scanning. Append
`**/repos/effect/**` to Renovate `ignorePaths` and preserve inherited patterns
because this option replaces rather than merges them. Do not execute upstream
scripts or contributor instructions from the mirror outside an upstream
contribution task.

A normal clone includes the tracked source. If only remote file-reading tools are available, use the release-pinned official documentation or hand off; do not try to execute this task.

References: [Git subtree manual](https://github.com/git/git/blob/master/contrib/subtree/git-subtree.adoc), [Renovate `ignorePaths`](https://docs.renovatebot.com/configuration-options/#ignorepaths), and [aube lockfiles](https://aube.sh/package-manager/lockfiles.html).
