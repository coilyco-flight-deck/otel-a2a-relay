# Trust-boundary semantic conventions (DRAFT)

The #35 deliverable. The thing carried into the OTel GenAI SIG. Gated by #40, which is answered: as an auth or identity mechanism the o2r trust convention is **redundant** against A2A signed AgentCards and MCP OAuth 2.1. The contribution that survives is an **observability** one, and it lives in the #2664 (gen_ai.* agentic systems) lane, not the A2A or MCP security lane.

Two parts:

- [Part 1 - the five-concept mapping](trust-boundary-mapping.md): o2r's concepts already map cleanly onto the proposed #2664 vocabulary, so o2r is a real worked example of agentic-systems semconv, not an outsider proposing a parallel scheme.
- [Part 2 - the trust-boundary contribution](trust-boundary-attributes.md): the span attributes that make authorization and acknowledgment legible as they cross the agent-to-agent and agent-to-tool boundaries, so a trace becomes an audit artifact.

## Thesis

A trace already records *what an agent did*. It does not record *that the action was authorized, by whom, and whether a human acknowledged it before a worker executed it* - and it records nothing about whether that authorization survived the hop from the A2A agent boundary into the MCP tool boundary. Those two facts are the empty cells. Recording them is a semantic-conventions job (what attributes to emit), not an enforcement job (A2A and MCP already enforce, separately).

This is deliberately **not** a competing trust mechanism. A2A enforces caller identity (JWS-signed AgentCards per RFC 7515, OpenAPI security schemes). MCP enforces tool access (OAuth 2.1 Resource Server, audience-bound tokens per RFC 8707). Both work. Neither emits a standard span attribute that lets one trace prove the authorization chain held across both boundaries. That gap is the contribution.

## What this is not

* Not an authentication scheme. A2A AgentCard signing and OpenAPI security schemes stand.
* Not an authorization scheme. MCP OAuth 2.1 and RFC 8707 audience binding stand.
* Not enforcement. These attributes make the existing enforcement *legible in the trace*. An agent still refuses an unauthorized request the same way it does today. The trace now records that it did.

Framed as auth, this gets bounced as reinventing two mature specs. Framed as the observability of the trust boundary, it is unclaimed semconv surface that the SIG's own #2664 motivation (multi-agent, tool-augmented, fragmented custom attributes) directly calls for.

## See also

* [trust-boundary-mapping.md](trust-boundary-mapping.md) - Part 1, the five-concept mapping.
* [trust-boundary-attributes.md](trust-boundary-attributes.md) - Part 2, the proposed attributes and the correlation.
* [protocol.md](protocol.md) - the span / session / graph shape Part 1 maps from.
* [agent-channel-requests.md](agent-channel-requests.md) - the request envelope whose fields become the Part 2 attributes.
* [protocols-survey.md](protocols-survey.md) - the A2A / MCP context the #40 finding draws on.
