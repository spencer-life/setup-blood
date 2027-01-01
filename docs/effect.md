# Adopt Effect when the application needs it

Effect is an optional TypeScript library, not a template default.
Consider it when the application has several interacting typed failures,
retry policies, concurrency, resources with cleanup, or dependency injection
that ordinary functions and existing framework facilities no longer express
clearly. Keep the app's package manager, lockfile and workspace boundaries.
For new apps, follow [stack setup](stacks.md#javascript-and-typescript).

## Add it to the application

Preserve the project's current Effect major unless a migration is requested.
This example applies to a new aube project choosing v4. Check the current
release and support status before adopting it. The
[Effect 4.0 announcement](https://effect.website/blog/releases/effect/40)
describes the stable release and package scope:

```sh
mise exec -- aube add effect@4.0.0
```

Effect v4 requires TypeScript 5.9 or newer in strict mode, as described by its
[installation guide](https://effect.website/docs/v4/getting-started/installation).
Preserve an existing compatible TypeScript version and major. If TypeScript is
absent, add a pinned compatible version such as the tested 5.9.3; if the
existing version is too old, check framework compatibility before choosing an
intentional upgrade.
Add Effect to the owning package's manifest and lockfile, and approve only
dependency build scripts whose effects have been reviewed. Keep the project's
current install, scripts, and mise check pipeline as the owner of dependency
setup and validation.

Adopt Effect in bounded modules as their behavior benefits from it. Translate
expected failures into typed errors and compose effects where they cross real
operation boundaries. Use services and layers when a module has actual runtime
dependencies or needs test substitution. Run effects at an outer application
boundary, and use scopes for resources whose lifetime must be closed reliably.
Keep framework routing, rendering, request, and lifecycle boundaries in the
framework; integrate at those edges instead of rewriting the application or
creating a competing service container. Add focused tests for failure,
retry, resource cleanup, and injected services where those behaviors matter.

Follow the [Intent discovery rule in stacks](stacks.md#dependency-guidance-and-tanstack)
before substantive TypeScript work. The tested Effect release did not provide
an Effect skill, so use the official, version-matched documentation and source
as the reference rather than assuming a dependency skill is available. For
Effect `4.0.0`, start with its
[release-pinned LLMS.md](https://github.com/Effect-TS/effect/blob/67ba4e46a11ccda0b6761578bfd22c04ae00167d/LLMS.md),
[scheduling](https://effect.website/docs/v4/scheduling/using-schedules),
[layers](https://effect.website/docs/v4/requirements-management/layers), and
[scope](https://effect.website/docs/v4/resource-management/scope) guides.
Read focused examples and tests for the installed release, and import the
published `effect` package in application code.

## Optional Effect diagnostics

For projects using Effect, the official [devtools guide](https://effect.website/docs/v4/getting-started/devtools)
offers this agent setup request:

> Install and enable <https://github.com/Effect-TS/tsgo> in this project using
> `npx @effect/tsgo setup --help`.

`--help` discovers setup options; it does not enable the integration. Check the
current compatibility matrix first; the native integration requires TypeScript
7+. Keep toolchain upgrades intentional and validate Deno compatibility
separately. Review compiler/Oxlint patches and expose diagnostics through the
project's existing mise checks, preserving its package manager and scripts.

## Optional source reference

When official, version-matched docs and tests leave a specific implementation
question unanswered, use the [optional Effect source reference](effect-reference.md).
