# Proton Pass and CI secrets

Proton Pass is the preferred secret source when a project needs credentials.
The base checks do not need any. Use `pass-cli run` with its default output masking
to supply secrets only to the command that consumes them. Do not print secrets,
disable masking, inject plaintext files, or commit real secret references.

## Local Codex and ChatGPT

Use the existing approved Proton session and protected profile when available.
Codex's machine-specific agent skill can resolve the configured item privately;
the repository must not rely on its personal filesystem path. Keep that agent's
scoped token/session separate from CI. Do not replace working `gh`, credential
manager, or SSH authentication merely because Pass is available.

In environments without a CLI or authenticated session, prepare the non-secret
work and hand off the credential-dependent step. Never ask someone to paste a
token or secret into chat. In Cloud, configure credentials through environment
settings and verify whether the execution phase can access them; setup secrets
may not persist into that phase.

For local reference files, use a protected ignored file containing references
and non-secret values only. Pass it to `pass-cli run --env-file` and the consumer
command. Do not create a plaintext `.env` of resolved values. A session must not
be cached, committed, or attached to a handoff. For configured AI-agent access,
include a concise `PROTON_PASS_AGENT_REASON` on remote operations.

## GitHub Actions integration

Proton publishes a CLI installer Action. Its recommended noninteractive
authentication uses a Personal Access Token, provided through
`PROTON_PASS_PERSONAL_ACCESS_TOKEN`. Create a **separate CI token**, limited to
the required vault/item, with viewer access and an appropriate expiry. Templates
do not provision this token or GitHub secrets. Token availability depends on the
Proton plan. CLI sessions last two hours; authenticate per ephemeral job.

When a project adds real credential-dependent tests or deployment, create a
dedicated trusted workflow/job. Put the CI token in the relevant GitHub environment
secret `PROTON_PASS_PERSONAL_ACCESS_TOKEN` and the required reference in a secret
such as `PROTON_DATABASE_URL_REF`. Use environment gates and least-privilege
permissions appropriate to the operation. Do not expose these to untrusted PR
code; do not use `pull_request_target` as a secret-access shortcut.

Example **steps for a trusted job**, after checkout and mise setup, once the
project has an actual `integration:test` task:

```yaml
- name: Install and authenticate Proton Pass CLI
  uses: protonpass/install-cli-action@9a5ae5819440dc2cb1c154823193ea30f18926e3 # v1
  with:
    version: '2.4.2'
    platform: linux-x86_64
    hash: 4089bdf5981140ac5bee65d2d79bf98767537f54d33197b79e5f86c630714842
  env:
    PROTON_PASS_PERSONAL_ACCESS_TOKEN: ${{ secrets.PROTON_PASS_PERSONAL_ACCESS_TOKEN }}
- name: Run credential-dependent tests
  run: pass-cli run -- mise run integration:test
  env:
    DATABASE_URL: ${{ secrets.PROTON_DATABASE_URL_REF }}
    PROTON_PASS_AGENT_REASON: CI integration tests
```

The installer verifies the binary hash and logs in when the token is supplied.
The second step resolves its reference for the child command and masks output.
Review/version the action, CLI, and matching platform hash together. Do not cache
the Pass session or export resolved secrets to every subsequent workflow step.
For sensitive actions, review exit codes and avoid automatic retries of commands
with side effects. Ordinary template CI never invokes this example.

Proton also offers a secret-loading Action that can export values to later steps.
Prefer the command-scoped CLI approach here to keep secret exposure limited.
No Proton credential, real reference, vault item, or authentication configuration
is created or changed by this template's setup.

References: [Proton CLI login](https://protonpass.github.io/pass-cli/commands/login/),
[token scope and expiration](https://proton.me/support/pass-access-tokens),
[official installer Action](https://github.com/protonpass/install-cli-action),
and [masked command execution](https://protonpass.github.io/pass-cli/commands/contents/run/).

The trusted-job example requires the actual consuming task, approved CI access
and scoped credentials already configured through the supported secure route.
Expect the consumer's exit status and masked output; nonzero authentication,
reference or task errors block the operation. Inspect the consumer and access
without printing values or automatically retrying side effects. This template
does not execute or attest a credential-dependent integration; verify it in the
adopted project and record unavailable coverage explicitly.
