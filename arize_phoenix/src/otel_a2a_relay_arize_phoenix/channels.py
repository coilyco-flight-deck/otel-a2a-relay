"""Project a real Agent Channel event log onto the topology span shape.

An Agent Channel is a star: every agent posts to one channel, the channel
is the hub. That is exactly the shape `viz.reduce_spans` already renders,
so this module's only job is to translate one channel's append-only event
log (`o2r channel events <id>`) into the Phoenix-shaped spans the reducer
consumes, ordered by `created_at`, with all host/network-identifying text
scrubbed before it can reach an on-screen label.

The scrub is mandatory, not optional: channel payloads routinely carry
tailnet IPs and host FQDNs, and the rendered GIF ships in a public repo.
`channel_events_to_spans` runs every on-screen string through `sanitize`,
and `assert_clean` is the belt-and-suspenders gate the regen step calls
before it writes the GIF.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from typing import Any

# --- scrub -------------------------------------------------------------

# Any dotted quad (covers tailnet 100.x, RFC1918, public) and any *.ts.net
# host. We over-scrub on IPs rather than try to allow-list RFC1918: an
# on-screen log line never needs a literal address to tell its story.
_IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
_FQDN = re.compile(r"\b[\w-]+\.ts\.net\b")
_WS = re.compile(r"\s+")

# Fields we are willing to surface in the log, in priority order. All are
# short human notes the agents wrote about what they were doing.
_SUMMARY_KEYS = (
    "goal",
    "summary",
    "note",
    "desc",
    "plan",
    "concept",
    "outcome",
    "event",
    "status",
)

# Terminal / failure signals scanned in the (lowercased) payload blob.
_DONE_WORDS = ("resolved", "landed", "ready", "applied", "done", "complete")
_FAIL_WORDS = ("fail", "error", "blocked", "timeout", "unreachable")

# `state` events are channel online-roster heartbeats - membership pings,
# not work. They repeat and add nothing to the topology story, so the
# default projection drops them and keeps the substantive hops
# (spec / comms / status / log).
DROP_KINDS = frozenset({"state"})

LOG_LINE_MAX = 60


def sanitize(text: str) -> str:
    """Strip host/network-identifying tokens and collapse whitespace."""
    text = _IP.sub("<ip>", text)
    text = _FQDN.sub("<host>", text)
    return _WS.sub(" ", text).strip()


def _payload(ev: dict[str, Any]) -> dict[str, Any]:
    p = ev.get("payload")
    if isinstance(p, str):
        try:
            p = json.loads(p)
        except json.JSONDecodeError:
            return {"_": p}
    return p or {}


def summarize(ev: dict[str, Any]) -> str:
    """One scrubbed log line for an event: `<kind>: <first short note>`."""
    p = _payload(ev)
    body = ""
    for key in _SUMMARY_KEYS:
        v = p.get(key)
        if isinstance(v, str) and v.strip():
            body = v.strip()
            break
    line = f"{ev['kind']}: {body}" if body else str(ev["kind"])
    return sanitize(line)[:LOG_LINE_MAX]


def compact_agent(author: str) -> str:
    """`claude-<os>-<host>-<tag>[-pronouns]` -> short, legible leaf id.

    Host names are meaningful (kai-server, kai-desktop-tower) and safe to
    keep; the os prefix and pronoun suffix are noise for a node label.
    """
    s = author
    if s.startswith("claude-"):
        s = s[len("claude-") :]
    s = re.sub(r"-(she-her|he-him|they-them)$", "", s)
    s = re.sub(r"^(macos|linux|windows)-", "", s)
    s = s.replace("kais-macbook-pro", "macbook").replace("kai-desktop-tower", "tower")
    return s


def status_for(ev: dict[str, Any], *, is_last: bool) -> str:
    """Map an event to a hop status the renderer colors."""
    blob = json.dumps(_payload(ev)).lower()
    if any(w in blob for w in _FAIL_WORDS):
        return "failed"
    if is_last or any(w in blob for w in _DONE_WORDS):
        return "completed"
    return "working"


def channel_events_to_spans(
    events: list[dict[str, Any]],
    session_id: str,
    *,
    drop_kinds: frozenset[str] = DROP_KINDS,
) -> list[dict[str, Any]]:
    """Translate a channel event log into Phoenix-shaped topology spans.

    Each event becomes one span: the channel is the hub (`agent.name=o2r`),
    `graph.node.parent_id` is the posting agent, so the reducer draws the
    hop agent -> hub. Spans are emitted in `created_at` order; the renderer
    animates by start time. `drop_kinds` filters out roster-heartbeat noise
    (`state`) by default; pass an empty set to keep every event.
    """
    evs = sorted(
        (e for e in events if e.get("kind") not in drop_kinds),
        key=lambda e: e["created_at"],
    )
    spans: list[dict[str, Any]] = []
    for i, ev in enumerate(evs):
        leaf = compact_agent(ev["author"])
        start = datetime.fromisoformat(str(ev["created_at"]).replace("Z", "+00:00"))
        end = start + timedelta(seconds=1)
        spans.append(
            {
                "name": f"channel.{ev['kind']}",
                "spanKind": "SERVER",
                "startTime": start.isoformat(),
                "endTime": end.isoformat(),
                "attributes": {
                    "session": {"id": session_id},
                    "agent": {"id": "relay", "name": "o2r"},
                    "graph": {"node": {"parent_id": leaf}},
                    "o2r": {
                        "task": {"state": status_for(ev, is_last=i == len(evs) - 1)},
                        "message": {"text": summarize(ev)},
                    },
                },
                "events": [],
            }
        )
    return spans


def assert_clean(spans: list[dict[str, Any]]) -> None:
    """Raise if any on-screen text still carries an IP or tailnet host."""
    leaks: list[str] = []
    for s in spans:
        text = s["attributes"]["o2r"]["message"]["text"]
        leaks += _IP.findall(text) + _FQDN.findall(text)
    if leaks:
        raise ValueError(f"sanitize gate failed, on-screen text leaked: {sorted(set(leaks))}")
