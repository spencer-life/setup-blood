# Task navigation map

[agent-map.json](agent-map.json) indexes this repository's own guidance. Root
[AGENTS.md](../AGENTS.md) remains the entry point and source of root instructions.
Match readable triggers to the task; use multiple routes where needed. Follow
`reads` in array order, expanding a `route` reference in place. A read without
`when` is required for a matching route. A nonempty `when` states the condition
for reading that document or route; evaluate it from actual task context.
Do not load unrelated routes by default. `tasks` names existing mise tasks to
consult or run when canonical guidance calls for them; listing does not authorize
execution. No map entry changes instruction precedence, permissions or native
skill activation.

Version 1 has exactly `version` and `routes`. Each route has a unique kebab-case
`id`, readable `trigger`, `scope` (`project`, `template`, or `design`), ordered
`reads`, and `tasks`. Each read has exactly one `doc` (repository-relative Markdown
path, optionally with a heading anchor) or `route` ID, and optionally `when`.
Unknown fields, missing targets, unsafe paths, empty conditions and route cycles
fail offline checks. Official references live in the relevant canonical guides.

After initialization, preview `mise run project:adapt -- --scope undecided`.
Use `ui` for UI applications, including backend work within those applications;
use `established-non-ui` only when the whole project has that established scope.
Add `--apply` to prune template routes, prune design routes for established non-UI
projects, and remove creation links from root instructions. Preserve the map link
when rewriting AGENTS.md for the actual stack. For UI scope the same task
moves [stack-matched specialists](skills.md#invocation-and-portability) into
project discovery. Established non-UI scope returns managed UI specialists
to the inactive catalog. Undecided scope leaves package placement alone.
Review both old and new paths and commit the moves with the project. Then
follow [project adaptation](project-adaptation.md) to personalize guidance and
review callers before deleting unused documentation. Repeated runs are safe.
Treat inherited [work records](work/README.md) marked as template history as
provenance. Remove them only after reviewing references.

`mise run lint` and `mise run ci` validate the map offline; focused regressions run
through `mise run test`. When changing document headings, tasks or routes, update
the map together with their canonical guidance.
