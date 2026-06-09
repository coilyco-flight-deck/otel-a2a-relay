# Topology and animated session visualization

## Static topology

![Relay topology, simplest case: one client, one relay, one peer, one trace](../assets/topology.png)

The simplest shape the relay supports: one client, one relay, one peer, one trace. The [LUCA-flow demo](../examples/luca-flow/README.md) runs eight workers, an orchestrator, a planner, a validator, and a deployer through this same relay, with star-topology enforcement, retries, a deliberate crash, and a rogue worker the relay gates.

The peer registry comes from `OTEL_A2A_RELAY_PEERS=A=http://...,B=http://...` (the Makefile sets it). If a `metadata.agent.target` has no registered peer, the relay synthesizes a completed Task and skips the forward.

Diagram source: [`../scripts/render_topology.py`](../scripts/render_topology.py). Regenerate with `uv run --with matplotlib python scripts/render_topology.py`.

## Animated session topology

`assets/topology.png` is the protocol-shape cartoon; `assets/real-session-topology.gif` (the README hero) is the temporal one: real OTel spans for one session, animated by start time against the same star.

The hero comes from a real Agent Channel run. The o2r CLI's event log is the source:

```sh
make channel-capture           # re-freeze the fixture from a live channel (default DWUW)
make gif-real-update           # render assets/real-session-topology.gif from the fixture
```

`channel-capture` pulls one channel's events, projects each onto a span (channel as hub, each posting agent a leaf), scrubs every host/network identifier, and freezes the sanitized spans to `arize_phoenix/tests/fixtures/real_runs/`. `gif-real-update` renders that frozen fixture.

The renderer reduces spans into hops (parent -> agent), auto-detects the relay hub, sorts leaves alphabetically for a stable palette, and animates each hop in start-time order. Roster-heartbeat (`state`) events are dropped. Two hops in the same tick bow their arcs in opposite directions, so a forward-and-return pair reads as crossings. The same renderer drives live Phoenix spans when pointed at a running `session.id`.

Determinism is baked in: the same frozen fixture produces a byte-identical GIF. A synthetic-span fixture in `arize_phoenix/tests/fixtures/sessions.py` is the renderer's byte-exact baseline (`arize_phoenix/assets/session-topology.gif`), so a renderer regression fails CI before any hero drifts. The renderer is Pillow-only; Pillow's freetype is per-platform, so the baseline is regenerated on Linux via `make gif-fixture-update-ci-replay` (docker) or the `regen-gif-baseline` workflow (see [ci.md](ci.md)).

The viz extra is opt-in (`uv sync --extra viz`); `make gif` does this automatically. The base relay install stays Pillow-free.

## See also

- [../README.md](../README.md) - intro and overview.
- [../examples/luca-flow/README.md](../examples/luca-flow/README.md) - the multi-agent demo behind the hero.
