---
name: animation-playground
description: Search Animation Playground and retrieve verified source for reusable web interactions, transitions, gestures, reveals and motion hooks. Use for frontend implementation or when a user names a Playground animation.
---

# Animation Playground

## Choose an interaction

Start with the purpose, existing components and motion owner. For a known
Playground ID, go straight to its details. Otherwise use the read-only
Animation Playground plugin's `search_animations` with a short generic query.
Keep private code and project data out of searches. Use `list_collections` for
browsing and `browse_animations` for an interactive picker on request.
Inspect `get_animation` for fit, controlled state, limitations and reduced motion.
Prefer existing controls when they already do the job.

## Retrieve the implementation

1. Use `get_animation_source` with the catalog `id` and one `format` (`tsx`,
   `jsx` or `html`). Start at `offset` 0. Follow each returned `nextOffset`
   until null. Keep the original source text unchanged. Use `get_motion_hook`
   for hooks and `get_installation` for dependencies and usage.
2. Verify the UTF-8 SHA-256 of the combined source against the plugin's
   `sha256` before editing. For an ordered JSON array of plugin results,
   use the bundled Python 3 script from this skill's directory. It accepts
   structured results or JSON text blocks and writes a new file only after
   verification. Substitute the actual ID, format and a fresh scratch path.

   ```sh
   python3 scripts/source.py article-transition tsx --chunks --out sample.tsx < chunks.json
   ```

3. On a missing chunk or checksum mismatch, refetch from offset zero. Never
   fill gaps by guessing. Report any missing source or inability to verify.

## Direct fallback

If tools are unavailable, search the [public catalog](https://animation-playground.ketamized.chatgpt.site/ai/index.json)
locally by title, tags and description. Read the selected entry's `brief`
and open its `source` JSON URL. Extract `react.tsx`, `react.jsx` or `standaloneHTML`.
The script can fetch the chosen source directly. Pass `--sha256` with an
expected digest when available. A computed digest alone records the version.

```sh
python3 scripts/source.py article-transition tsx --out sample.tsx
```

For hooks, select one entry from the [hook index](https://animation-playground.ketamized.chatgpt.site/hooks/index.json).
Use approved network access only. If both paths fail, disclose the gap.

## Integrate and test

Review the downloaded code and [MIT license](https://animation-playground.ketamized.chatgpt.site/LICENSE)
before reuse. Adapt to existing tokens, state and dependencies.
Replace sample data and demo callbacks.
Preserve attribution, keyboard and touch behavior, cancellation, rapid
reversal and reduced motion. Exercise the actual interaction in both motion
modes. Report the chosen ID, retrieval path, verification and test coverage.
