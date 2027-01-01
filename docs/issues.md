# Issues as shared project state

## Choose a tracker

Reuse the owning issue when one exists. A trivial, self-contained hosted change
with no existing issue, follow-up or coordination needs can use its PR alone.
Record the problem, acceptance criteria and validation in the PR description.
For other hosted work, including project setup and maintenance, search existing
issues first and create one if needed. Use a [tracked work item](#local-only-projects-and-unavailable-github-access)
offline or in a local-only project. Keep secrets and sensitive data out of all trackers.

## Hosted projects

Use the available GitHub CLI or connector to keep the issue current within
authorization. Record acceptance criteria, status, validation and delivery link.
Link the owning issue in each related PR.
For a stack, use `Refs #42` on intermediate layers and `Closes #42` only on the
final delivery PR. Keep the issue open while required layers remain undelivered.
Confirm the merged result and acceptance criteria before marking work complete;
a local commit or open PR is not delivery.

## Optional issue mirror

When terminal tools are available, optional `gh-issue-sync` provides an ignored
Markdown mirror. Verify the new repository's origin and authenticate `gh` through
the environment's approved method before initializing it. The tasks pin version
`0.3.0` through mise without installing it during ordinary setup or CI:

```sh
mise run issues:init
mise run issues:pull
mise run issues:status
mise run issues:new -- "Describe the work"
mise run issues:plan
```

The new issue is a local draft with a `T`-prefixed ID. Edit its Markdown body, then
preview a scoped push, for example `gh-issue-sync push --dry-run T123abc`, before
the authorized `gh-issue-sync push T123abc`. If the sync CLI is not on PATH, use `mise run issues:plan -- <ID>` for the
scoped preview and the authorized direct GitHub route below for publication;
do not repeat task-tool version pins in `mise exec` arguments.
After publication the filename uses the real issue number. Scope later pushes to
that number. Remote creation, updates, comments, and closure follow the same
authorization as direct GitHub operations.

`gh-issue-sync sync` **pushes before it pulls**; do not use it as a read-only
refresh. Pull can encounter conflicts; inspect them rather than force-overwriting
local drafts. Verify actual GitHub state after publication or closure. For
confirmed delivery, close with available GitHub tools, or the installed CLI's
`gh-issue-sync close 42 --reason completed`.

Ignored `.issues/` drafts do not travel with a clone or Cloud task. Publish
updates within authority or preserve pending text in a tracked work item and
handoff. If a connector can manage GitHub issues, use it directly; lacking the
sync skill does not prevent issue tracking.

## Local-only projects and unavailable GitHub access

Create `docs/work/0001-short-title.md` using [the work-item guide](work/README.md).
Choose the next unused number. These versioned files are the tracker when the
project has no GitHub remote; they also preserve unpublished hosted work when
GitHub access is unavailable. Link the file in commit/branch handoffs.

For local-only projects, mark work complete after the validated change reaches
local `main`, recording the delivered commit. For hosted work awaiting delivery,
keep it open until its PR has merged. When access becomes available, publish the
issue within authority and record its link. GitHub then becomes the shared status
source; avoid maintaining two independently edited trackers.

Keep secrets out of issues, work items, and comments. Use the reporting route in
`SECURITY.md` for sensitive vulnerabilities.

## Direct CLI operations

Prerequisites: confirm `PROJECT_REPO` from the actual origin, approved access and
working `gh`. These reads return matching issue IDs/status/body; a nonzero error
means unavailable access or a bad target, not an empty tracker:

```sh
gh issue list --repo "$PROJECT_REPO" --state open --json number,title,url
gh issue view "$ISSUE" --repo "$PROJECT_REPO" --json number,title,body,state,url
```

Within authorized work-tracking scope, prepare an exact body file and create a
new issue with `gh issue create --repo "$PROJECT_REPO" --title "$TITLE" --body-file "$BODY_FILE"`,
or update the owning issue with `gh issue edit "$ISSUE" --repo "$PROJECT_REPO" --body-file "$BODY_FILE"`.
Expect exit `0` and verify the issue with the read above. Inspect partial state on
failure rather than blindly creating duplicates. A connector may use its exposed
issue operations or GitHub's `GET/POST/PATCH /repos/{owner}/{repo}/issues` endpoints
with the corresponding issue number; inspect its actual schema and authority.
