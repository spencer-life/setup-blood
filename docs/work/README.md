# Local work items

Store work items here for local-only projects or durable drafts awaiting GitHub
publication. Use `0001-short-title.md`, selecting the next unused number.
Keep secrets and private secret references out of these tracked files.

Use this small format, filling in the actual task:

```markdown
# Work item: title

Status: open
GitHub issue: pending or not applicable

## Problem

## Acceptance criteria

## Decisions and constraints

## Continuation

When unfinished work is paused or transferred, record the dated checkpoint here
using docs/context.md#record-a-handoff. Include the first next action and blockers.

## Validation

Commands, results, tested revision, evidence, and missing coverage.

## Delivery

Branch, PR when applicable, and delivered commit.
```

Record blocked or partial work honestly. Completed items retain their validation
and delivery links rather than being deleted. Follow [the issue workflow](../issues.md)
when moving a draft to GitHub or closing an item.

Keep the [handoff](../context.md#record-a-handoff) in this owning work item rather
than a second tracker. Omit continuation details when no work remains; record
actual delivery before marking the item complete.
