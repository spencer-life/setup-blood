# Maintain pristine skill packages

Use this only when adding, updating, or deliberately pruning skills. Ordinary
tasks use the [selector index](skills.md), not installation instructions.

## Add or update

1. Inspect existing repository/session/global providers and user disablement.
   Search for a skill only to fill a concrete gap. Use an available Find Skills,
   connected documentation tool, or the official upstream source; installation
   rankings do not establish quality, licensing, or permissions.
2. Resolve the upstream revision and review the **complete selected directory**,
   its required resources, license/notices, runtime needs, and proposed commands.
   Pin a full commit SHA. Keep upstream source checkouts outside skill discovery.
3. Copy that directory intact to `.agents/skill-catalog/<upstream-name>`. Preserve every
   file byte, relative path, executable mode, metadata field, and explicit-only
   rule. Never rewrite a skill, omit its resources, add invocation overrides, or
   follow a project symlink into a global installation. Do not run an installer
   that changes unrelated providers, hooks, global settings, or app dependencies.
4. Record the source repository, commit, original directory path, exact upstream
   Git tree hash, and file count in `.agents/skill-sources.json`. Copy required
   root-level license/notices unchanged under `.agents/skill-notices/<source>/`.
   When upstream declares a license only in `SKILL.md`, preserve that declaration
   and attribution; do not invent an upstream copyright notice or license file.
5. Update the short selector index and only affected project rules. Keep new
   instructions outside upstream packages. Review diffs before refreshing source
   identities; never bless changed files by recalculating a hash without checking
   upstream. Run offline integrity, repository CI, and actual host discovery.
   Record native selection and runtime execution separately from file integrity.

A Git tree identity covers the entire directory recursively: contents, paths,
file modes, and additions/deletions. The verifier never contacts upstream or
executes copied code. It detects drift from the reviewed manifest; it is not a
security audit or proof that the recorded commit is still upstream's latest.
Verify source identity through the existing GitHub connector/CLI before updates.
There is no automatic updater and no network installation in ordinary CI.

`rumdl` exclusions are limited to the listed upstream packages and upstream
notices so formatting does not alter copied bytes. Repository-authored routing,
maintenance guidance, and tests remain linted. `.gitattributes` preserves upstream
bytes. Keep binaries, downloads, caches, and generated output outside packages;
use supported external cache locations, not source-directory edits.

## Adapt a generated project

Keep the applicable set for the whole project. Backend work in a UI application
does not make its UI skills obsolete. For an established non-UI project, remove
unused **whole packages**, their manifest entries, unused source notices, and
catalogue links together after reviewing callers. The adaptation task moves matching whole packages between the
catalog and native discovery. It leaves unrecognized and project-owned
directories in place. Each classified directory must exist in exactly one
location. Keep the same per-package byte preservation and lint settings in
both locations. Verify the active and dormant trees together. Preserve a package unchanged while its need is
undecided; do not trim individual references to reduce discovery context.

Project-owned skills may coexist in other directories under `.agents/skills/`.
Enumerate their directory names in the manifest's separate `project_owned` list;
keep upstream copies in `packages`. Every installed directory must appear in
exactly one classification; unknown directories and stale project-owned entries
fail validation. Add native discovery tests for newly authored skills separately.
Global copies and plugin settings are not owned by template adaptation. Refresh
the actual Cloud checkout/environment when needed; changing this template does
not update existing application repositories.
