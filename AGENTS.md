# Agent instructions

Workspace conventions load globally via `~/.claude/CLAUDE.md` -> `agentic-os-kai/AGENTS.md`. This file covers only what is specific to this repo. Deeper subsystem detail lives in [`docs/`](docs/).

## Scope

Repo-local operating rules for `otel-a2a-relay` (the `o2r` relay and its protocol). Universal doctrine comes from the global base; only repo-specific conventions live here.

## Project shape

A [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/): backend-agnostic `core/` relay, `channels/` Agent Channel layer, `arize_phoenix/` and `tempo_grafana/` backend extensions, and the `examples/luca-flow/` demo. See [README.md](README.md) for the layout and [docs/FEATURES.md](docs/FEATURES.md) for the inventory.

## Repo boundaries

This is a **public repo**. Same rules as the "treat as public" surface: no LAN or public IPs, addresses, real names, secondary email aliases, or private identity tags. Role-based descriptors only in issues, PRs, commits, and docs. Deploy artifacts live in-tree (`core/chart/`, `core/Dockerfile`); only the GitOps deployment state lives elsewhere.

## Commands

Agents cannot run bare `make` / `uv` / `python` / `docker compose`. Route every dev command through the cli-guard gate. Canonical allowlist: [`.ward/ward.yaml`](.ward/ward.yaml) (the `ward` gate); [`.coily/coily.yaml`](.coily/coily.yaml) is the transition bridge that runs locally today (`coily exec <verb>`). Keep the two `commands:` blocks in sync and add new verbs to both before invoking.

## Validation

`docs/protocol.md` is the canonical spec. If the doc and the implementation disagree, the doc wins unless a real Phoenix harness run proves the doc wrong. Never ship a protocol change without re-running the harness against a real Phoenix - "mentally simulated" is how v0 shipped wrong. The sequencing gate, validation queries, and DB-reset recipe are in [docs/harness.md](docs/harness.md). Run `pre-commit run --all-files` before committing.

## Safety

Public-safe at all times (see Repo boundaries): no secrets, opaque ids, or host/network identifiers in tracked files. The `channel-capture` path scrubs host and network identifiers before any fixture lands in the repo.

## Cross-repo contracts

The operator-facing CLI is the standalone `o2r` tool (`coilyco-flight-deck/otel-a2a-relay-cli`); this repo ships only the relay (serve mode, A2A endpoints, OTLP emitter, the channel HTTP routes). When a feature spans both, file the relay-side issue here and the CLI-verb issue there, cross-linked.

## Release

The protocol version lives in the doc heading (`# Protocol vX.Y`); bump it on any harness-revalidated spec-shape change, not for prose-only edits. The relay binary gets its own semver once there is a binary. Canonical history lives on Forgejo; the GitHub mirror stays PR-gated.

## Agent rules

Be direct and precise. Update [docs/FEATURES.md](docs/FEATURES.md) in the same commit when a change adds, removes, or materially reshapes a feature. Keep the README / AGENTS / docs/FEATURES trifecta in sync.

## See also

- [README.md](README.md) - human-facing intro and quickstart.
- [docs/FEATURES.md](docs/FEATURES.md) - inventory of what ships today.
- [docs/harness.md](docs/harness.md) - Phoenix sequencing gate, validation queries, DB resets.
- [.coily/coily.yaml](.coily/coily.yaml) and [.ward/ward.yaml](.ward/ward.yaml) - allowlisted commands. Route through the gate, not bare `make` / `uv` / `python`.

Cross-reference convention from [coilysiren/agentic-os#59](https://github.com/coilysiren/agentic-os/issues/59). This repo is the worked example.
