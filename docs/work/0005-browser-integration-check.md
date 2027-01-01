# Work item: Check browser integration capabilities early

Status: complete
GitHub issue: none for original work; tracked here; follow-up [#72](https://github.com/spencer-life/project-template/issues/72).
Template history: Added for the focused browser integration guidance change in PR #70.

## Problem

Web UI work should discover useful annotation and WebMCP capabilities before
implementation, while keeping ordinary UI independent of optional host support.

## Acceptance criteria

- Route applicable web UI work to capability checks early.
- Keep Annotations Extensibility for feedback separate from WebMCP actions.
- Preserve fallbacks, user authorization, privacy, and host-specific verification.

## Validation

- Markdown lint for changed docs.
- Agent map route validation.
- JSON parsing and diff whitespace checks.

## Delivery

Branch `docs/browser-integration-capability-check`; merged [PR #70](https://github.com/spencer-life/project-template/pull/70), merge commit `77ba7b0610a46405b6f31dd83f11bf0a5c7fda2e`.
