# Goal-driven web and mobile tests

Consider optional [e2e](https://github.com/tester-army/e2e) when goal-driven
actions add value for a meaningful journey, or the project already uses it. It
complements visual and accessibility review. Keep the incumbent framework when
it covers ordinary deterministic behavior; do not migrate suites for a few flows.

Pin a compatible Node version with mise and install pinned `e2e` and compatible
web or mobile engine packages as development dependencies using the project's
established package manager. Expose narrow setup and test commands through
mise. Before authoring or running tests, read the version-matched skill with
`e2e guide [topic]` or from `node_modules/e2e/skills/e2e/SKILL.md`; verify the
path in the installed version. The package's `docs/` is a reference fallback.
Follow [skill discovery](../skills.md) for invocation. If the host cannot run
the tool, consult its docs and an available browser, or hand off.

Start with one important flow locally. Use exact locators and
assertions without a model when they express the behavior. For ambiguous
decisions, use one `agent.act` per goal and follow each act with an exact
locator assertion of its outcome. Inspect the run report and failure artifacts
before changing the test or app. The cache replays only actions later verified
by a passing check; `agent.assert`, `agent.waitFor`, and `agent.extract` run
live. Read current docs for budgets, timeouts, and cache controls. Strict replay
catches stale recordings, but does not cap model spend.

CI defaults to read-only caching; without restored or reviewed committed
recordings, it starts empty and live agent work can call a model. Measure local
runs before adding CI. Review recordings before sharing them, and never let
untrusted PRs write caches consumed by privileged jobs. Follow [template
maintenance](../template-maintenance.md#review-actions-changes) when adding CI
or shared caches. Use synthetic data, limit app content sent to the selected
model provider, and use least-privilege test credentials as described in
[secrets guidance](../secrets.md). Treat reports, traces, screenshots, and
cache entries as sensitive artifacts. Before 1.0, pin versions and review
compatibility before upgrades.

See the upstream [coding-agent guide](https://e2e.tester.army/docs/coding-agents),
[quickstart](https://e2e.tester.army/docs/quickstart),
[cache](https://e2e.tester.army/docs/cache), [CI](https://e2e.tester.army/docs/ci),
and [security](https://e2e.tester.army/docs/security) docs.
