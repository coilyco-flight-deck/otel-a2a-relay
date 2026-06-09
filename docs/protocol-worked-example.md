# Worked example: the client-side bursts

A streams a task to B, B completes, A acks: three traces, one session. Task ID `T` is A2A-native, minted by the relay when `message/stream` is called. This page covers A's two client-side bursts; B's task execution (the meat) is in [protocol-worked-example-task.md](protocol-worked-example-task.md).

## Trace 1: A's outgoing burst (CLIENT side)

Root span `a2a.client.send`:

```
name:                a2a.client.send
openinference.span.kind: AGENT
session.id:          <S>
agent.id:            A
agent.name:          <from A's Agent Card>
graph.node.id:       A
peer.agent.id:       B
o2r.method:          message/stream
o2r.task.id:         T
rpc.system:          jsonrpc
rpc.service:         a2a
rpc.method:          message/stream
```

Child span `a2a.message.send` for the actual outgoing payload:

```
name:                a2a.message.send
openinference.span.kind: LLM   # if the message is model output
                               # else AGENT
agent.id:            A
input.value:         <message.parts as JSON>
input.mime_type:     application/json
```

Trace ends when the JSON-RPC call returns the task handle. Streaming continues in [Trace 2](protocol-worked-example-task.md).

## Trace 3: A's read / ack burst

Root span `a2a.client.recv`:

```
name:                a2a.client.recv
openinference.span.kind: AGENT
session.id:          <S>
agent.id:            A
graph.node.id:       A
graph.node.parent_id: B
o2r.method:          tasks/get   # or implicit on stream-close
o2r.task.id:         T
```

A's downstream processing of the result lives as children here. Out of scope for the relay.

## See also

- [protocol-worked-example-task.md](protocol-worked-example-task.md) - Trace 2, B's task execution.
- [protocol.md](protocol.md) - the protocol overview.
