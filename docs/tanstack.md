# Choosing TanStack for a feature

Start with the behavior a user needs and check what the existing stack already
handles. Follow [stack choices](stacks.md) for substantial decisions. Adopt only
the packages that fill a gap. Leave the base template and simple sites unchanged.

## Choose by need

| Library | Consider it when | Skip it when |
| --- | --- | --- |
| [Query](https://tanstack.com/query/latest) | Several screens reuse server data, or edits require background refresh, invalidation or optimistic feedback. | One server render, fetch or existing framework cache already covers the flow. |
| [Router](https://tanstack.com/router/latest) | A client app needs typed routes, validated URL filters or coordinated loading. | The framework already owns navigation. Keep its router. |
| [Start](https://tanstack.com/start/latest) | A new full-stack app needs server functions or server rendering and the deployment target supports it. | A static site, client-only Vite app or existing framework meets the requirements. Start includes Router. |
| [Table](https://tanstack.com/table/latest) | Users combine sorting, filtering, grouping, selection or pagination in a grid. | A semantic table or list with simple sorting is enough. |
| [Form](https://tanstack.com/form/latest) | Fields depend on each other or need complex, asynchronous validation. | Native inputs and existing validation suffice. Always validate writes on the server. |
| [Virtual](https://tanstack.com/virtual/latest) | Profiling shows that rendering many rows or cards causes slow scrolling. | The list is short or network traffic is the bottleneck. Page the data separately. |

Use the project's components for presentation and interaction. A headless table
still needs accessible markup, keyboard behavior and focus management.

- [Store](https://tanstack.com/store/latest) can help with shared client state
  when component state and context become unwieldy.
- [DB](https://tanstack.com/db/latest) fits local collections with reactive joins
  or incremental views. Specify persistence, sync and conflict handling before
  relying on it for offline edits. A cached API response alone rarely needs DB.
- [AI](https://tanstack.com/ai/latest) is worth comparing with the existing SDK
  when multiple providers or shared streaming and tool interfaces are required.

## Keep one owner for each kind of state

**Searchable catalog.** Keep shareable filters and page numbers in the URL.
If using Query, include the effective filters and page in the query key. Let
[route loaders](https://tanstack.com/router/latest/docs/guide/external-data-loading)
prefetch through the same query options that the view uses. With server paging,
sort and filter the entire result on the server. Table can render the current
page. Test a shared link, reload and Back, and inspect requests for duplicates.

**Autosaving editor.** Keep drafts, timers and focus local. Query can own saved
records. Pick [freshness](https://tanstack.com/query/latest/docs/framework/react/guides/important-defaults)
per resource and update or invalidate affected views after a save. Protect dirty
inputs from background refresh. For optimistic updates, reconcile failures
without losing newer edits. Try rapid edits with delayed or failed responses.

[Mutations](https://tanstack.com/query/latest/docs/framework/react/guides/mutations)
can overlap. Serialize writes per record where needed and enforce version checks
on the server for concurrent writers. Give retries to one layer when combining
Query with [Effect](effect.md). For offline editing, test reload and reconnect
with pending writes.

## Add and verify

Check [release status](https://tanstack.com/libraries), framework adapters,
peer requirements and deployment compatibility during the
[dependency review](dependency-freshness.md). Keep the app's installer and
lockfile. For example, a React app using aube that needs only Query can run
`mise exec -- aube add @tanstack/react-query` in its owning package.

When using Query, reuse a stable browser `QueryClient`. Isolate [server caches per request](https://tanstack.com/query/latest/docs/framework/react/guides/ssr)
and scope private data by account. Clear private cached and persisted data on
sign-out and test switching accounts. Never put credentials in keys.

Verify the original problem on a representative screen. Compare requests on
repeat visits for Query, or rendered rows and frame times for Virtual. Check
loading, empty and error states, keyboard navigation and focus after scrolling.
Record the chosen packages, what they own and the evidence in existing project
docs or the owning PR. Remove experiments that add complexity without a benefit.
