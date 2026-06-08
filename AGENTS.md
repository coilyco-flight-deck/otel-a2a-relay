# Agent instructions

Workspace conventions load globally via `~/.claude/CLAUDE.md` -> `agentic-os-kai/AGENTS.md`. This file covers only what is specific to this repo.

---

## Allowlisted commands

Agents cannot run bare `make`, `uv`, `python`, or `docker compose` in this repo. Route every dev command through the cli-guard gate, which reads the repo allowlist.

This is a coilyco-flight-deck repo, so the canonical allowlist is [`.ward/ward.yaml`](.ward/ward.yaml) (the contributor-facing `ward` gate). [`.coily/coily.yaml`](.coily/coily.yaml) is kept in parallel as a transition bridge until the `ward` binary is installed fleet-wide, and is what runs locally today (`coily exec <verb>`). Keep the two `commands:` blocks in sync; `ward lint` checks each verb against the Makefile (`run` == `make <verb>`, description == the target's `## desc`).

Dev verbs: `sync`, `test`, `test-core`, `test-channels`, `test-arize-phoenix`, `test-tempo-grafana`, `lint`, `fmt`, and the phoenix/protocol harness verbs. Add new verbs to both files before invoking them; do not bypass.

## Public repo

This is a public repo. Same rules as coilyco-ai's "treat as public" surface: no LAN IPs, public IPs, addresses, real names, secondary email aliases, or private identity tags. Role-based descriptors only when referring to people in issues, PR bodies, commit messages, or docs.

## Protocol doc is the source of truth

`docs/protocol.md` is the canonical specification of the agent-activity-to-OTel-span mapping. A2A is the wire format implemented today; the spec is shaped so other wire formats can map onto the same span / session / graph shape without breaking the protocol contract. The relay's job is to be a faithful implementation of the spec. The harness's job is to validate it against a real Phoenix.

If the doc and the implementation disagree, the doc wins by default and the code gets fixed. The exception is when a Phoenix harness run surfaces a real finding that the doc got wrong - then the doc gets rewritten and the version bumped (v0 -> v0.1 was the first such cycle, see otel-a2a-relay#1 for the precedent).

Do not ship a protocol change without re-running the harness. "Mentally simulated" is how v0 ended up wrong about Resource attributes and span links.

## Sequencing gate

The order is fixed:

1. Protocol doc + harness updated together.
2. Harness re-run against a real Phoenix instance (`phoenix serve` locally, or the always-on Phoenix stack from `arize_phoenix/docker/docker-compose.yml` via `make phoenix-up`). Both the GraphQL spans query and the Sessions query must show the new attributes where the spec calls for them.
3. Only then: relay code changes that depend on the new shape.

Skipping step 2 is how the spec drifts from reality. Do not skip it even when "the change is small."

## Validating against Phoenix

See README quickstart for the bring-up recipe. Two GraphQL queries cover the validation surface:

- Per-span attribute check:
  ```graphql
  { projects(first:1) { edges { node { spans(first:20) { edges { node { name spanKind attributes } } } } } } }
  ```
- Sessions grouping check:
  ```graphql
  { projects(first:1) { edges { node { sessions(first:5) { edges { node { sessionId numTraces } } } } } } }
  ```

Phoenix's REST API at `/v1/projects/<id>/spans` shows span attributes too, but does NOT show OTel Resource attributes or span links. If you need to confirm what Phoenix is actually exposing, GraphQL introspection is authoritative:

```graphql
{ __type(name:"Span") { fields { name } } }
```

If a field you expect is not on this list, Phoenix is dropping it and the spec needs to compensate. v0.1 dropped Resource attributes and span links specifically because of this introspection.

## Phoenix DB resets

`phoenix serve` keeps state in `~/.phoenix/phoenix.db`. Across version upgrades the migration can fail with `alembic.script.revision.ResolutionError: No such revision or branch '...'`. Fix is `rm ~/.phoenix/phoenix.db` and restart - the harness is single-shot, the DB is disposable.

## Operator surface is the standalone `o2r` CLI

Channel management is **first-class, top-level, and exclusive to o2r** - this repo subsumes the agent-channel protocol. Two repos split the surface:

- **This repo** ships the relay: `serve` mode, A2A endpoints, OTLP emitter, the `/agent-channel` HTTP routes. File relay-side issues here.
- **[`coilyco-flight-deck/otel-a2a-relay-cli`](https://forgejo.coilysiren.me/coilyco-flight-deck/otel-a2a-relay-cli)** ships the standalone Go `o2r channel <verb>` CLI (list, handoff, request, verify, merge, ...). File CLI-verb issues there. When a feature spans both, file the relay route here and the verb there, cross-linked.

The old `coily channel <verb>` surface is **gone** - coily no longer manages channels. Do not file channel CLI issues against `coily`, and do not route channel operations through it.

## Versioning

Protocol versions live in the doc heading (`# Protocol vX.Y`). Bump on any spec-shape change that the harness has revalidated. Don't bump for prose-only edits.

The relay binary itself will get its own semver once there is a binary. For now the protocol version is the only version that matters.

## Deploy

Each layer's deploy artifacts live **in-tree** so they version with the code: the chart in `<layer>/chart/`, the Dockerfile in `<layer>/`. The core relay ships `core/chart/` + `core/Dockerfile` (build context `core/`; the image installs `otel-a2a-relay-core` from the surrounding source, not a git ref). The packaged chart and image are published to the homelab OCI registry by CI. Validate locally through the gate: `helm-lint-core`, `helm-template-core`, `image-core`.

Only the GitOps deployment **state** (per-env values, namespace, tailnet exposure, the ArgoCD `Application`) lives outside this repo, in [coilyco-bridge/deploy](https://forgejo.coilysiren.me/coilyco-bridge/deploy); it references the OCI-published chart. This reverses the older "deploy surface lives in its own repo, do not add a Dockerfile or chart here" rule (otel-a2a-relay#25). Tracking: otel-a2a-relay#45.

## See also

- [README.md](README.md) - human-facing intro and quickstart.
- [docs/FEATURES.md](docs/FEATURES.md) - inventory of what ships today.
- [.ward/ward.yaml](.ward/ward.yaml) - canonical allowlisted commands (ward gate); [.coily/coily.yaml](.coily/coily.yaml) is the transition bridge. Agents route through the gate, not bare `make` / `uv` / `python`.

Cross-reference convention from [coilysiren/coilyco-ai#313](https://github.com/coilysiren/coilyco-ai/issues/313). This repo is the worked example.
