# Trust-boundary semconv - Part 2: the trust-boundary contribution

Part 2 of the [trust-boundary semconv writeup](trust-boundary-semconv.md). The new idea: span attributes that make **authorization and acknowledgment legible as they cross the agent-to-agent and agent-to-tool boundaries**, so a trace becomes an audit artifact.

Two boundaries, both crossed in a normal agentic run, neither currently legible in a trace.

* **Agent-to-agent (A2A) boundary** - one agent authorizes another to begin a unit of work. A2A authenticates the caller. It does not record the *intent* envelope: which role was authorized to do which class of action, whether the action was destructive, and whether a named human acknowledged it.
* **Agent-to-tool (MCP) boundary** - an authorized agent then calls tools. MCP authorizes the tool call under its own OAuth scopes. Nothing links that tool call back to the agent-to-agent authorization that permitted it. The two OAuth/JWS worlds never reference each other in the trace.

## Proposed attributes

Namespaced under `gen_ai.authorization.*` to sit beside the existing `gen_ai.*` agent attributes rather than under any wire-protocol prefix. Illustrative names, to firm up in SIG discussion.

* `gen_ai.authorization.action.class` - string - free-form short class of the authorized action (for example `rotate-credential`, `purge-cache`). The semantic unit a human reasons about, coarser than an OAuth scope.
* `gen_ai.authorization.action.destructive` - boolean - whether the action is destructive. The single bit that flips an action from routine to acknowledgment-gated.
* `gen_ai.authorization.acknowledged_by` - string - identity of the principal (human or issuing agent) who acknowledged a destructive action before a worker executed it. Empty for non-destructive actions. This is the attribute that makes #2664's "human input" Action type *auditable*, not just *present*.
* `gen_ai.authorization.envelope_ref` - string - a resolvable reference to the authorization envelope (a forge URL, a signed-artifact digest). The provenance pointer a reviewer follows.
* `gen_ai.authorization.boundary` - enum (`agent_to_agent`, `agent_to_tool`) - which boundary this span sits on. Lets a query select exactly the crossing points.

## The correlation that does the work

The novel mechanism is a **span link from the MCP tool-call span back to the A2A task span that authorized it**, carrying `gen_ai.authorization.envelope_ref`. With that link, one trace answers the question no current convention can: "this tool call ran under that agent-to-agent authorization, acknowledged by that human." The relay sits exactly on the seam between the two boundaries, so it is the natural emitter. This is the part nobody else owns, and it is what the #38 landscape map should show as the empty coverage cells.

## Sources

* A2A enterprise / security guidance - https://a2a-protocol.org/latest/topics/enterprise-ready/
* A2A v1.0 spec (AgentCard JWS, security schemes) - https://a2a-protocol.org/latest/specification/
* MCP authorization (OAuth 2.1 Resource Server, RFC 8707) - https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
* OTel semconv #2664 (gen_ai agentic systems) - https://github.com/open-telemetry/semantic-conventions/issues/2664

## See also

- [trust-boundary-semconv.md](trust-boundary-semconv.md) - the thesis and framing.
- [trust-boundary-mapping.md](trust-boundary-mapping.md) - Part 1, the five-concept mapping.
- [agent-channel-requests.md](agent-channel-requests.md) - the request envelope whose fields become these attributes.
