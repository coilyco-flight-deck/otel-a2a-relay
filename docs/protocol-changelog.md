# Protocol changelog

Version history for the [o2r protocol](protocol.md). The current shape is v0.4. What each version changed:

## v0.4

Retires the colony / multi-tenant framing from `tracing.bootstrap()` (see [otel-a2a-relay#121](https://github.com/coilysiren/otel-a2a-relay/issues/121)) to align with the local-only substrate shape luca adopted on 2026-05-12:

- **`<namespace>.colony` resource attribute renamed to `<namespace>.deployment`.** The old key encoded a per-colony multi-tenant deployment that is not a real use case for a local-only substrate.
- **`product_area` parameter dropped.** Was the "hard-boundary slice within a deployment" knob - a per-tenant routing concept that does not exist in the local-only shape. Phoenix project name is now derived from `<deployment>` alone.
- **Bootstrap docstring de-coloned.** No more "enterprise install" / "colony-defined" language.

## v0.3

Layered on data-legibility additions surfaced by real Phoenix sessions (see [otel-a2a-relay#93](https://github.com/coilysiren/otel-a2a-relay/issues/93)):

- **Sessions propagate via OpenInference's `using_session(...)` context manager**, not just hand-set `session.id` attributes. Every relay-emitted span sits inside `using_session(context_id)` so any nested OpenInference-instrumented call inherits the session ID.
- **Every span carries `agent.role`.** Workers, validators, planners, orchestrators are no longer anonymous in per-role analysis.
- **Every erroring relay span carries `o2r.relay.failure_class`.** Coarse, machine-readable bucket (`topology_violation`, `peer_disconnect`, `peer_404`, `timeout`, `peer_jsonrpc_error`, `unknown`). Mirrors the Phoenix `relay_failure_class` annotation config.
- **`tracing.bootstrap()` no longer auto-emits a `tracing.session.start` smoke span.** It is opt-in via `emit_readme_span=True`.

## v0.2

- **Wire-protocol attributes renamed from `a2a.*` to `o2r.*`** (`o2r.task.id`, `o2r.task.state`, `o2r.message.text`, `o2r.peer.target`, `o2r.relay.mode`, `o2r.method`, ...). Span names (`a2a.task`, `a2a.client.send`, ...) keep the `a2a.*` prefix because they label A2A wire events.
- **`tracing.bootstrap()` entrypoint** added. See [protocol-tracing.md](protocol-tracing.md).

## v0.1

- **Resource attributes moved to spans.** v0 put agent identity on the Resource; Phoenix does not expose Resource attributes, so v0.1 moved it onto spans.
- **`graph.node.*` replaced span links** for cross-trace topology, since Phoenix does not expose span links. See [protocol-validation.md](protocol-validation.md).

## See also

- [protocol.md](protocol.md) - the current protocol shape.
- [protocol-validation.md](protocol-validation.md) - the Phoenix findings behind the v0 -> v0.1 rewrites.
