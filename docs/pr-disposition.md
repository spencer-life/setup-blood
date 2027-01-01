# Recommend a PR disposition

Review evidence and recommend one outcome. This rubric does not grant
independent authority for closure, takeover or deployment. Merge authority
follows the [risk-based Git workflow](git-workflow.md#risk-based-merge-policy):
eligible routine PRs may auto-merge; high-risk PRs need specific user approval
and independent review.

| Recommendation | Use when | Evidence and next step |
| --- | --- | --- |
| Merge | The change is wanted and all applicable gates are satisfied | Identify risk, full current head SHA, intended base/diff, required checks/reviews, unresolved conversations and deployment effects. Auto-merge eligible routine PRs; request specific approval for high-risk PRs |
| Close | The change is superseded, unwanted, redundant or cannot be accepted | Explain the concrete reason and link the replacement or remaining work; confirm closure authority |
| Fix contributor branch | The intent is sound and a bounded correction can preserve the contributor's branch | Verify explicit write authority and contributor consent where needed; designate one writer, coordinate the fix and rerun affected checks at the new full SHA |
| Take over on a new branch | The intent is sound but branch access, scope or abandoned work makes a separate branch appropriate | Start from the intended base in an isolated checkout; preserve contributor authorship and link the original PR/commits; explain the takeover and leave the original disposition explicit |

Before recommending, distinguish passed, failed, skipped, unavailable and
intentionally inapplicable checks. Missing coverage remains a blocker even when
executed checks pass. Inspect effective repository rules and reassess risk against the
actual head before merging; a changed SHA invalidates stale evidence and
any high-risk approval. Do not weaken checks, baselines or protection to make a recommendation
green.

One task owns branch writes and merge handling. Another reviewer observes and
reports; it does not start competing fixes. For a takeover, preserve author
metadata when carrying commits forward. Use an accurate `Co-authored-by` trailer
only for actual contribution, with a verified identity; do not invent an email
or claim authorship. Cite the original PR and source commits in the handoff.

A useful recommendation contains the disposition, repository/PR, full head SHA,
risk classification, covered and missing checks, unresolved findings, proposed
writer/branch, attribution, whether user approval is needed and next step.
For an eligible routine PR, identify the auto-merge/direct-merge route.
Report local preparation separately from confirmed remote delivery.
