# Protocol conventions

The attribute and span-shape conventions for the [o2r protocol](protocol.md).

- **Agent identity = span-level attributes.** Every span the relay emits on agent X's behalf carries `agent.id`, `agent.name`, `agent.role`, and the graph attributes redundantly. Phoenix does not surface `Resource` attributes, so they cannot live there. The relay's own `service.name` is fine on the Resource because it never needs to be queryable per-span.
- **`agent.role` is the broad role** in the agent topology (`relay`, `orchestrator`, `planner`, `validator`, `worker`, `deployer`). Consumers may add a parallel `agent.specialization` for narrower per-worker analysis (`designer`, `curator`, `science_writer`, ...). The relay never inspects either; consumers query against them.
- **Sessions ride on `using_session(context_id)`** plus a redundant `session.id` span attribute. The redundant attribute makes Phoenix's Sessions tab work without OpenInference instrumentation in the loop; the context manager propagates the session to anything OpenInference-instrumented that runs inside.
- **`user.id` rides on `using_user(sender_id)`** plus a redundant `user.id` attribute. Phoenix's per-user filters and the User column in the Sessions tab consume it.
- **Task = one root span**, lifetime = task lifetime, state in events. Not one trace per task. Multiple tasks in the same session share `session.id`.
- **Messages = mixed.** Content-bearing initial sends and final completions are spans (LLM kind). Streaming chunks and protocol-level state pings are span events. Rule of thumb: if it would render as a node in the trace tree, it is a span. If it would render as a tick on a timeline, it is an event.
- **Streaming and sync share span shape.** Sync is the degenerate case where the task span opens, fires one `stream_chunk` event with `final: true`, ends with a child completion span. The relay does not branch on sync vs stream at the span layer.
- **Topology = `graph.node.*` attributes**, not span links. Span links may be emitted alongside but are not load-bearing.
- **Failure classification = `o2r.relay.failure_class`** on any erroring relay span. Stable, machine-readable bucket. Pairs with the `relay_failure_class` annotation config in Phoenix.

## Relay-management surface (out of protocol)

Some endpoints on the relay are operational, not protocol. They affect routing decisions but do not change the wire shape between agents, and they do not change span shape. They live outside the protocol and below the sequencing gate. Adding or changing them does not require a harness re-run.

- **`POST /peers`** - register a peer dynamically with `{id, url, role}`. Role is one of `orchestrator | planner | validator | worker | deployer`. Used by transient processes (a worker that boots, registers, takes one task, exits, deregisters) so the relay does not need a static env-var registry for choreographies that spin agents up and down.
- **`DELETE /peers/{id}`** - deregister.
- **Star-topology enforcement** - toggleable via `OTEL_A2A_RELAY_STAR_ENFORCE=1`. When on, `message/send` is rejected with JSON-RPC error `-32010` if neither sender nor target carries the `orchestrator` role; an `a2a.relay.reject` span is emitted instead of `a2a.task`. Peers without registered roles are not enforced (preserves legacy A/B dogfood behavior). The enforcement is a property of the deployment, not of the A2A spec.

Both are exercised by the `examples/luca-flow/` demo. The wire format and span shape they produce are unchanged from v0.1.
