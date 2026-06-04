# Trust-boundary semantic conventions (DRAFT)

The #35 deliverable. The thing carried into the OTel GenAI SIG. Gated by #40, which is answered: as an auth or identity mechanism the o2r trust convention is **redundant** against A2A signed AgentCards and MCP OAuth 2.1. The contribution that survives is an **observability** one, and it lives in the #2664 (gen_ai.* agentic systems) lane, not the A2A or MCP security lane.

Two parts. Part 1 is the credibility move: o2r's concepts already map cleanly onto the proposed #2664 vocabulary, so o2r is a real worked example of agentic-systems semconv, not an outsider proposing a parallel scheme. Part 2 is the new idea: the span attributes that make **authorization and acknowledgment legible as they cross the agent-to-agent and agent-to-tool boundaries**, so a trace becomes an audit artifact.

## Thesis

A trace already records *what an agent did*. It does not record *that the action was authorized, by whom, and whether a human acknowledged it before a worker executed it* - and it records nothing about whether that authorization survived the hop from the A2A agent boundary into the MCP tool boundary. Those two facts are the empty cells. Recording them is a semantic-conventions job (what attributes to emit), not an enforcement job (A2A and MCP already enforce, separately).

This is deliberately **not** a competing trust mechanism. A2A enforces caller identity (JWS-signed AgentCards per RFC 7515, OpenAPI security schemes). MCP enforces tool access (OAuth 2.1 Resource Server, audience-bound tokens per RFC 8707). Both work. Neither emits a standard span attribute that lets one trace prove the authorization chain held across both boundaries. That gap is the contribution.

## Part 1 - the five-concept mapping

o2r's five first-class concepts, each against the #2664 vocabulary (Tasks, Actions, Agents, Teams, Artifacts, Memory), the A2A object it rides on, and the o2r span attributes that already carry it. Proof that o2r speaks semconv today.

* **Session** - #2664 run / context grouping - A2A `contextId` - o2r `session.id` (deterministic `sha256(repo:issue)[:16]`), propagated via OpenInference `using_session(...)`. One session groups many traces, one trace per agent burst.
* **Agent** - #2664 Agents - A2A AgentCard identity - o2r `agent.id`, `agent.name`, `agent.role` (enum: relay, orchestrator, planner, validator, worker, deployer), optional `agent.specialization`. Identity rides on span attributes because Phoenix drops Resource attributes.
* **Task** - #2664 Tasks (the minimal trackable unit of work) - A2A Task (`taskId`, lifecycle) - o2r `o2r.task.id`, `o2r.task.state`, one root span per task with state transitions as span events, not child spans.
* **Message / Action** - #2664 Actions (the execution mechanism: tool call, LLM query, API request, human input) - A2A Message - o2r content sends emitted as LLM-kind spans, streaming chunks and state pings as span events. The span-vs-event rule is the same legibility instinct #2664 needs.
* **Graph / Topology** - #2664 Teams and inter-agent relationships - A2A peer relationship - o2r `graph.node.id`, `graph.node.parent_id` (the handoff chain), via OpenInference explicit graph attributes rather than span links.

The one #2664 concept o2r does not yet model is **Memory**. Worth naming explicitly as out of scope so the mapping is honest rather than overclaiming coverage.

## Part 2 - the trust-boundary contribution

Two boundaries, both crossed in a normal agentic run, neither currently legible in a trace.

* **Agent-to-agent (A2A) boundary** - one agent authorizes another to begin a unit of work. A2A authenticates the caller. It does not record the *intent* envelope: which role was authorized to do which class of action, whether the action was destructive, and whether a named human acknowledged it.
* **Agent-to-tool (MCP) boundary** - an authorized agent then calls tools. MCP authorizes the tool call under its own OAuth scopes. Nothing links that tool call back to the agent-to-agent authorization that permitted it. The two OAuth/JWS worlds never reference each other in the trace.

### Proposed attributes

Namespaced under `gen_ai.authorization.*` to sit beside the existing `gen_ai.*` agent attributes rather than under any wire-protocol prefix. Illustrative names, to firm up in SIG discussion.

* `gen_ai.authorization.action.class` - string - free-form short class of the authorized action (for example `rotate-credential`, `purge-cache`). The semantic unit a human reasons about, coarser than an OAuth scope.
* `gen_ai.authorization.action.destructive` - boolean - whether the action is destructive. The single bit that flips an action from routine to acknowledgment-gated.
* `gen_ai.authorization.acknowledged_by` - string - identity of the principal (human or issuing agent) who acknowledged a destructive action before a worker executed it. Empty for non-destructive actions. This is the attribute that makes #2664's "human input" Action type *auditable*, not just *present*.
* `gen_ai.authorization.envelope_ref` - string - a resolvable reference to the authorization envelope (a forge URL, a signed-artifact digest). The provenance pointer a reviewer follows.
* `gen_ai.authorization.boundary` - enum (`agent_to_agent`, `agent_to_tool`) - which boundary this span sits on. Lets a query select exactly the crossing points.

### The correlation that does the work

The novel mechanism is a **span link from the MCP tool-call span back to the A2A task span that authorized it**, carrying `gen_ai.authorization.envelope_ref`. With that link, one trace answers the question no current convention can: "this tool call ran under that agent-to-agent authorization, acknowledged by that human." The relay sits exactly on the seam between the two boundaries, so it is the natural emitter. This is the part nobody else owns, and it is what the #38 landscape map should show as the empty coverage cells.

## What this is not

* Not an authentication scheme. A2A AgentCard signing and OpenAPI security schemes stand.
* Not an authorization scheme. MCP OAuth 2.1 and RFC 8707 audience binding stand.
* Not enforcement. These attributes make the existing enforcement *legible in the trace*. An agent still refuses an unauthorized request the same way it does today. The trace now records that it did.

Framed as auth, this gets bounced as reinventing two mature specs. Framed as the observability of the trust boundary, it is unclaimed semconv surface that the SIG's own #2664 motivation (multi-agent, tool-augmented, fragmented custom attributes) directly calls for.

## Sources

* A2A enterprise / security guidance - https://a2a-protocol.org/latest/topics/enterprise-ready/
* A2A v1.0 spec (AgentCard JWS, security schemes) - https://a2a-protocol.org/latest/specification/
* MCP authorization (OAuth 2.1 Resource Server, RFC 8707) - https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
* OTel semconv #2664 (gen_ai agentic systems) - https://github.com/open-telemetry/semantic-conventions/issues/2664
* o2r protocol (the five concepts) - [`protocol.md`](protocol.md)
* o2r trust convention (the envelope shape) - [`agent-channel-requests.md`](agent-channel-requests.md)

## See also

* [`protocol.md`](protocol.md) - the span / session / graph shape Part 1 maps from.
* [`agent-channel-requests.md`](agent-channel-requests.md) - the request envelope whose fields become the Part 2 attributes.
* [`protocols-survey.md`](protocols-survey.md) - the A2A / MCP context the #40 finding draws on.
