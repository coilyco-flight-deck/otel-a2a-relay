# Agent protocol survey

A reference comparison of agent communication protocols circa May 2026, viewed through the lens of what the `otel-a2a-relay` cares about. The relay translates A2A wire traffic into OpenTelemetry spans for Phoenix, so the survey weighs each protocol on wire format, transport, semantics, and observability hooks. It is a survey, not a recommendation.

## Scope and non-goals

This document is a survey only. It does not propose a protocol change for `otel-a2a-relay`. The relay targets A2A and that stays put. The point of the survey is to:

- Pin down what A2A actually is, in the same vocabulary used for its peers.
- Give future contributors a cheap-to-skim map when someone asks "could we also relay X".
- Make the dimensions we care about (observability hooks especially) explicit.

Out of scope: implementation guides, performance benchmarks, security analysis, opinions on which protocol "wins". Where a fact comes from a primary source, the URL is inline.

The four axes used throughout:

- **Wire format** - the bytes on the wire (JSON-RPC, REST/JSON, gRPC/protobuf, JSON-LD).
- **Transport** - the channel underneath (HTTP, SSE, WebSocket, stdio, gRPC streaming).
- **Semantics** - what the protocol models as first-class (tasks, messages, tools, sessions, capabilities, agents, resources). The relay's spans need to map back to first-class concepts.
- **Observability hooks** - anything in the spec that helps with tracing: trace-context propagation, request IDs, session/conversation IDs, span-link-friendly fields. Absences are called out too.

## Protocols covered

Each follows the same shape: wire format, transport, semantics, observability hooks, maturity / governance, primary sources.

1. [A2A (Agent2Agent Protocol)](protocols-survey-a2a.md) - what the relay speaks.
2. [MCP (Model Context Protocol)](protocols-survey-mcp.md) - agent-to-tool, not agent-to-agent.
3. [ACP (IBM Research / BeeAI)](protocols-survey-acp.md) - archived, folded into A2A.
4. [AGNTCY (Cisco / Linux Foundation)](protocols-survey-agntcy.md) - a substrate stack.
5. [Agora and LMOS](protocols-survey-agora-lmos.md) - Oxford research and the Eclipse WoT-shaped protocol.
6. [OpenAI Agents SDK and Realtime API](protocols-survey-openai.md) - a vendor pattern, not a protocol.
7. [Comparison summary](protocols-survey-comparison.md) - all of the above side by side.

## Where this leaves the relay

A2A's first-class `taskId` and `contextId` plus its explicit endorsement of W3C Trace Context and OpenTelemetry give the relay a clean target. Among the protocols surveyed, A2A is the one with the most observability-shaped surface area to map onto. MCP is adjacent (agent-to-tool) but well-served by the OTel semconv when needed. AGNTCY SLIM is a substrate, not a competitor at the same layer. ACP merged in. LMOS, Agora, and the OpenAI SDK are not directly relevant to the relay's problem space in May 2026.

The relay does not need to change protocols. This document records why.
