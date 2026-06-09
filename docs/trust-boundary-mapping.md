# Trust-boundary semconv - Part 1: the five-concept mapping

Part 1 of the [trust-boundary semconv writeup](trust-boundary-semconv.md). The credibility move: o2r's concepts already map cleanly onto the proposed #2664 vocabulary, so o2r is a real worked example of agentic-systems semconv, not an outsider proposing a parallel scheme.

o2r's five first-class concepts, each against the #2664 vocabulary (Tasks, Actions, Agents, Teams, Artifacts, Memory), the A2A object it rides on, and the o2r span attributes that already carry it. Proof that o2r speaks semconv today.

* **Session** - #2664 run / context grouping - A2A `contextId` - o2r `session.id` (deterministic `sha256(repo:issue)[:16]`), propagated via OpenInference `using_session(...)`. One session groups many traces, one trace per agent burst.
* **Agent** - #2664 Agents - A2A AgentCard identity - o2r `agent.id`, `agent.name`, `agent.role` (enum: relay, orchestrator, planner, validator, worker, deployer), optional `agent.specialization`. Identity rides on span attributes because Phoenix drops Resource attributes.
* **Task** - #2664 Tasks (the minimal trackable unit of work) - A2A Task (`taskId`, lifecycle) - o2r `o2r.task.id`, `o2r.task.state`, one root span per task with state transitions as span events, not child spans.
* **Message / Action** - #2664 Actions (the execution mechanism: tool call, LLM query, API request, human input) - A2A Message - o2r content sends emitted as LLM-kind spans, streaming chunks and state pings as span events. The span-vs-event rule is the same legibility instinct #2664 needs.
* **Graph / Topology** - #2664 Teams and inter-agent relationships - A2A peer relationship - o2r `graph.node.id`, `graph.node.parent_id` (the handoff chain), via OpenInference explicit graph attributes rather than span links.

The one #2664 concept o2r does not yet model is **Memory**. Worth naming explicitly as out of scope so the mapping is honest rather than overclaiming coverage.

## See also

- [trust-boundary-semconv.md](trust-boundary-semconv.md) - the thesis and framing.
- [trust-boundary-attributes.md](trust-boundary-attributes.md) - Part 2, the new attributes.
- [protocol.md](protocol.md) - the span / session / graph shape this maps from.
