# Worked example: B's task execution

Trace 2 of the [worked example](protocol-worked-example.md) - the AGENT side, the meat. B executes the task A streamed to it.

Root span `a2a.task`. Lifetime = task lifetime.

```
name:                a2a.task
openinference.span.kind: AGENT
session.id:          <S>
agent.id:            B
agent.name:          <from B's Agent Card>
graph.node.id:       B
graph.node.parent_id: A
o2r.task.id:         T
o2r.task.state:      working   # updated to terminal state at span end
```

State changes are span events, not separate spans:

```
event: o2r.task.state_change   { from: submitted, to: working,   ts: ... }
event: o2r.task.state_change   { from: working,   to: completed, ts: ... }
```

Streaming chunks. Each SSE frame from B back to A is a span event on the task span:

```
event: a2a.message.stream_chunk
       { seq: 0, message.role: agent, parts: [...], final: false }
event: a2a.message.stream_chunk
       { seq: 1, ..., final: false }
event: a2a.message.stream_chunk
       { seq: 2, ..., final: true }
```

Rationale for events-not-spans on chunks: a 200-token streaming response is 200 spans of structural noise that obscure the Agent Graph. Events keep the chunk timeline queryable without polluting the trace tree. Phoenix renders span events inline.

The terminal completion message is upgraded to a child span so it shows up as a node in the trace tree and Phoenix's message timeline:

```
name:                a2a.message.send
openinference.span.kind: LLM
parent:              a2a.task
agent.id:            B
output.value:        <final message.parts as JSON>
output.mime_type:    application/json
```

Span ends. `o2r.task.state` is set to terminal at end. Status code OK on `completed`, ERROR on `failed` or `canceled`.

## See also

- [protocol-worked-example.md](protocol-worked-example.md) - Traces 1 and 3, A's client-side bursts.
- [protocol.md](protocol.md) - the protocol overview.
