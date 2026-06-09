# Protocol survey: Agora and LMOS

Part of the [agent protocol survey](protocols-survey.md). Two research / early-stage protocols.

## Agora Protocol (Oxford research)

Agora is a research protocol from a University of Oxford team (paper submitted October 2024, arXiv 2410.11905). Interesting conceptually, not a shipping enterprise standard.

**Wire format** - Meta-protocol. Agora does not pin a wire format; it coordinates other protocols. Agents agree on a "Protocol Document" (PD), a plain-text description of a sub-protocol for a particular conversation type. Routine flows use compact machine-defined sub-protocols; rare flows fall back to natural language; mid-frequency flows use LLM-generated routines.

**Transport** - Whatever the negotiated sub-protocol uses. HTTP is the default in the reference work.

**Semantics** - The first-class object is the **Protocol Document**. Agents discover, propose, accept, and adapt PDs at runtime. The framing is the "Agent Communication Trilemma" between versatility, efficiency, and portability.

**Observability hooks** - None defined at the protocol level. Tracing would attach to the negotiated sub-protocol.

**Maturity** - Research, paper-and-demo level, not enterprise-deployed. It is a reasonable steel-man of "do we need a wire protocol at all, or can agents negotiate one per conversation". Primary sources: https://arxiv.org/abs/2410.11905, https://github.com/agora-protocol/paper-demo

## LMOS (Eclipse Foundation)

LMOS is an Eclipse Foundation project. The umbrella "Eclipse LMOS" contains an Arc framework (Kotlin DSL for LLM apps) and an LMOS Protocol. The protocol is in active development, with the docs noting "work in progress and contains empty sections".

**Wire format** - JSON-LD, chosen for "structured, machine-readable" metadata with linked-data interoperability. Agent and tool descriptions are JSON-LD documents.

**Transport** - Multiple; the spec deliberately does not pin one. HTTP, WebSocket, MQTT, and AMQP are candidates.

**Semantics** - Built on the W3C Web of Things (WoT) architecture. First-class concepts: agents, tools, agent/tool descriptions (JSON-LD), W3C DIDs, discovery, registries, agent groups. The pitch is "agents and tools are Things, in the WoT sense".

**Observability hooks** - The docs reference an "Observability" section but it was thin/empty in May 2026. Because transport is not pinned, you propagate W3C Trace Context using whatever the chosen transport supports. No protocol-level trace primitives.

**Maturity** - Eclipse Foundation, eyes on W3C standardization; v1 namespace published but protocol text work-in-progress. Primary sources: https://eclipse.dev/lmos/, https://github.com/eclipse-lmos/arc
