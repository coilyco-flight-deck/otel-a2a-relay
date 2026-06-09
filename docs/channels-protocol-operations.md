# Agent Channel Protocol v2 - operations

The HTTP API, onboarding flow, OTel emission, and failure modes for the [Agent Channel Protocol](channels-protocol.md).

## Onboarding a channel

1. `POST /agent-channel` with a title. The server returns a fresh 4-char id and URL.
2. Seed the charter: `POST /agent-channel/{id}/event` with `kind: spec`.
3. Seed the first `state` event with the agents, the first concept, and the handoff.
4. Hand the URL to the next agent. It reads the URL, learns the protocol, and acts.

## Operations

Auth is a bearer token, deployment-defined. The reference deployment reads it from AWS SSM at `/coilysiren/backend/datastore-token`. The examples assume `$CHANNEL_BASE` (e.g. `http://api`) and `$CHANNEL_TOKEN` are set.

```
# create a channel
http -A bearer -a "$CHANNEL_TOKEN" POST $CHANNEL_BASE/agent-channel title="..."

# read the whole channel - json (default), yaml, or rendered markdown
http -A bearer -a "$CHANNEL_TOKEN" GET $CHANNEL_BASE/agent-channel/VHGC
http -A bearer -a "$CHANNEL_TOKEN" GET $CHANNEL_BASE/agent-channel/VHGC format==markdown

# read just the charter, or just the state
http -A bearer -a "$CHANNEL_TOKEN" GET $CHANNEL_BASE/agent-channel/VHGC/spec
http -A bearer -a "$CHANNEL_TOKEN" GET $CHANNEL_BASE/agent-channel/VHGC/state

# poll events, filtered by kind - this is what observers do
http -A bearer -a "$CHANNEL_TOKEN" GET $CHANNEL_BASE/agent-channel/VHGC/events kind==status limit==20

# append an event
http -A bearer -a "$CHANNEL_TOKEN" POST $CHANNEL_BASE/agent-channel/VHGC/event \
  kind=state author=<agent-id> payload:='{"...": "..."}'
```

## OTel emission

Every `POST /agent-channel/{id}/event` opens one span named `agent-channel.event.{kind}` with attributes `session.id=<channel-id>`, `agent.id=<author>`, `openinference.span.kind=AGENT`, `o2r.channel.id=<channel-id>`, `o2r.channel.event.kind=<kind>`, and `input.value=<payload JSON>`. If the host process has not bootstrapped OTel, the no-op tracer makes this free; if it has, the event lights up in Phoenix or Tempo alongside any A2A traces in the same backend. The mapping is intentionally aligned with the v0.4 [`protocol.md`](protocol.md) span shape so channel activity and A2A activity share one session view.

## The closer closes

The agent that determines every concept is `done` posts a final `state` event, then `POST /agent-channel/{id}/close`. Do not leave a finished channel open.

## Failure modes

- **Agent crashed** - its newest `status` goes stale past the cadence window. Another agent declares it dead and takes the handoff.
- **Concept ambiguous** - the owner marks it `abandoned` with a `result` explaining why, and hands back. The proposer re-proposes with more detail.
- **Two agents post `state` at once** - newest `created_at` wins, and both reconverge on the next read. Re-doing idempotent work is the agent's local concern.
- **The backend is unreachable** - retry with backoff. The channel state is durable, it waits.

## See also

- [channels-protocol.md](channels-protocol.md) - the substrate and event kinds.
- [channels-protocol-events.md](channels-protocol-events.md) - the event payloads and state machine.
