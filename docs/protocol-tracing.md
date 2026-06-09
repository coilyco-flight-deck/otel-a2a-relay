# Tracing bootstrap

How a consumer stands up an OTel tracer that emits [o2r-shaped spans](protocol.md).

The relay is consumer-agnostic. Anything reading or writing o2r-shaped spans is a "consumer," and the relay never knows or hardcodes which one. To stand up an OTel tracer that emits into the right Phoenix project with the right resource attributes, a consumer calls `otel_a2a_relay.tracing.bootstrap(...)` once per process.

```python
from otel_a2a_relay.tracing import bootstrap

tracer = bootstrap(
    namespace="frob",          # required - logical system name (OTel service.namespace)
    deployment="acme",         # required - logical install identifier
    role="planner",            # required - this process's role (OTel service.name)
    deployment_env="prod",     # optional
    version="1.2.3",           # optional
    git_commit="deadbeef",     # optional
    extra_resource={...},      # optional - merged in last
)
```

Returns a configured `Tracer`. Side effects:

- Sets `PHOENIX_PROJECT_NAME` env var (if not already set) to the slugified `<deployment>`. The slug rule is: lowercase, `[a-z0-9-]`, collapse separators. Phoenix's exporter reads the env var.
- Resource attributes record `service.namespace=<namespace>`, `service.name=<role>`, `<namespace>.deployment=<deployment>`, plus any optional fields and `extra_resource`. The relay never inspects or special-cases the namespace.
- When the caller passes `emit_readme_span=True`, emits one `tracing.session.start` span with a `readme` attribute (`namespace=<x> deployment=<y> role=<r> version=<v>`). Off by default. The smoke span has zero IO and zero session context, so a real flow's project list stays free of it. Tests and one-off probes opt in.

What's out of scope:

- Auto-detecting consumer identity from env / git / process name. The bootstrap requires explicit args so the consumer is the source of truth.
- Multi-tenant exporter routing. One process, one Phoenix project.
- Helpers for setting consumer-flow attributes (`step`, `task_id`, `kind.in`, `kind.out`, `role`, `graph.node.*`). Those live in the consumer's namespace and the consumer sets them on its own spans.

## See also

- [protocol.md](protocol.md) - the protocol overview.
- [protocol-conventions.md](protocol-conventions.md) - the span-shape conventions.
- [harness.md](harness.md) - validating the bootstrapped output against Phoenix.
