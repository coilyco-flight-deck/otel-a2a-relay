# Phoenix-validated findings

What the [o2r protocol](protocol.md) harness confirmed and rewrote, run against Phoenix platform v15.4.0 via `phoenix serve` plus the harness posting the worked example. See [protocol-changelog.md](protocol-changelog.md) for the version-by-version evolution.

What the harness confirmed:

- `session.id` flows correctly. Sessions tab groups traces as expected.
- `openinference.span.kind` drives the rendered span kind (AGENT / LLM).
- Span events render under their parent span without polluting the trace tree.
- Three-traces-per-session topology works, multiple AGENT-kind roots under one session.
- Span event attributes (state changes, stream-chunk seq + final) all preserved.

What the harness rewrote in v0:

- **Resource attributes are not exposed by Phoenix.** Agent identity must live on spans, not on the Resource. v0 specified the opposite. v0.1 fixes it. (v0.2 still puts caller identity on the Resource via `bootstrap()` because non-Phoenix OTel consumers do read it; the relay's own span emission keeps the redundant span-level identity for Phoenix.)
- **Span links are not exposed by Phoenix.** v0 used links for cross-trace topology. v0.1 uses `graph.node.id` / `graph.node.parent_id` instead.

If a future Phoenix release changes any of these, the spec backs up again - see the [sequencing gate](harness.md#sequencing-gate).

## See also

- [protocol.md](protocol.md) - the protocol overview.
- [protocol-changelog.md](protocol-changelog.md) - the v0 -> v0.4 version history.
- [harness.md](harness.md) - the Phoenix harness and validation queries.
