# Protocol survey: MCP (Model Context Protocol)

Part of the [agent protocol survey](protocols-survey.md). Important framing: MCP is agent-to-tool, not agent-to-agent. The Anthropic spec describes hosts (LLM applications), clients (connectors inside a host), and servers (tool surfaces). The host is the agent; the server is a tool surface. There is no peer-to-peer agent semantics in the base protocol. People build agent-to-agent patterns by stacking MCP servers behind an agent, but that is a usage pattern, not a protocol feature.

This matters for the relay. MCP traffic is not A2A traffic. They can coexist in one process (an A2A-exposed agent might also speak MCP downstream to its tools), but the relay's pattern-matching is tuned for the agent-to-agent semantics A2A models.

**Wire format**

JSON-RPC 2.0. The canonical schema lives in TypeScript (`schema/2025-06-18/schema.ts`), with the spec text generated from it. Date-based versioning (`2024-11-05`, `2025-03-26`, `2025-06-18`, `2025-11-...`).

**Transport**

Two officially supported transports:

- **stdio** - the original, for local subprocess servers. Length-prefixed JSON-RPC over a process pipe.
- **Streamable HTTP** - the current HTTP transport, replacing the older HTTP+SSE transport. A single endpoint accepts both POST (request) and GET (server-initiated stream); the server may optionally use SSE to stream multiple messages. The 2026 roadmap signals stateless/scalable evolution but no new official transports.

**Semantics**

Server-side primitives offered to clients: **Resources** (URI-addressable context), **Prompts** (templated workflows), **Tools** (functions for the model to execute). Client-side primitives offered to servers: **Sampling** (server-initiated LLM calls), **Roots** (URI/filesystem boundaries), **Elicitation** (requests for user info). Utilities cover progress, cancellation, logging. Connection is stateful and capability-negotiated at handshake. An experimental "Tasks" primitive is in flight for the November 2025 spec.

**Observability hooks**

MCP does not define trace-context propagation in the base protocol. The OpenTelemetry semantic-conventions group filled the gap with a community spec.

- OTel semconv for MCP defines `mcp.method.name`, `mcp.session.id`, `mcp.protocol.version`, `mcp.resource.uri`, `jsonrpc.request.id`. Tool calls map to `gen_ai.operation.name = execute_tool`. **Development** stability, not stable.
- The semconv recommends propagating W3C Trace Context inside the request's `params._meta` bag (`traceparent`, `tracestate`, optional `baggage`). A convention layered over MCP, "likely to change".
- `progressToken` is a first-class mechanism for long-running operations - correlation-friendly but not a tracing primitive.

Net: instrumenting MCP for OTel works, but only if both ends agree on the semconv. Out of the box the spec gives you `jsonrpc.request.id` and that is it.

**Maturity and governance**

- Latest spec: November 2025; the widely-deployed snapshot through early 2026 is `2025-06-18`.
- Governance: Anthropic-led at the start; as of the 2026 roadmap, Working Groups + Core Maintainers.
- Adoption: very widespread; effectively the de-facto agent-to-tool standard.

**Primary sources**

- Spec entry point: https://modelcontextprotocol.io/specification/2025-06-18
- 2026 roadmap: https://blog.modelcontextprotocol.io/posts/2026-mcp-roadmap/
- OTel semconv for MCP: https://opentelemetry.io/docs/specs/semconv/gen-ai/mcp/
