"""Tests for the Agent Channel -> topology span projection and scrub gate.

`channels.py` is the only on-ramp for real channel data into a GIF that
ships in a public repo, so the scrub (`sanitize` / `assert_clean`) is the
load-relevant surface: every test here that touches text asserts no IP or
tailnet host survives. The projection tests pin the span shape the viz
reducer consumes (channel as hub, posting agent as leaf, start-time order)
and the roster-heartbeat drop that keeps the animation substantive.
"""

from __future__ import annotations

from typing import Any

import pytest
from otel_a2a_relay_arize_phoenix.channels import (
    DROP_KINDS,
    LOG_LINE_MAX,
    assert_clean,
    channel_events_to_spans,
    compact_agent,
    sanitize,
    status_for,
    summarize,
)


def _event(
    kind: str = "comms",
    author: str = "claude-linux-kai-server-ab12-she-her",
    created_at: str = "2026-06-01T00:00:00Z",
    payload: object = None,
) -> dict[str, Any]:
    return {"kind": kind, "author": author, "created_at": created_at, "payload": payload}


# --- sanitize ----------------------------------------------------------


def test_sanitize_scrubs_ipv4_any_range() -> None:
    # Tailnet 100.x, RFC1918, and public are all over-scrubbed alike.
    assert sanitize("hit 100.64.1.2 then 192.168.0.5 and 8.8.8.8") == "hit <ip> then <ip> and <ip>"


def test_sanitize_scrubs_tailnet_fqdn() -> None:
    # The opaque tailnet suffix is scrubbed; the meaningful leading
    # hostname (kai-server) is left intact, matching the SSM bright line.
    assert sanitize("ssh kai-server.tailabc.ts.net up") == "ssh kai-server.<host> up"


def test_sanitize_collapses_whitespace() -> None:
    assert sanitize("  many\t  spaces\n here  ") == "many spaces here"


# --- summarize ---------------------------------------------------------


def test_summarize_uses_first_priority_key() -> None:
    # `goal` outranks `summary`; the kind prefixes the body.
    ev = _event(kind="spec", payload={"summary": "second", "goal": "first"})
    assert summarize(ev) == "spec: first"


def test_summarize_falls_back_to_kind_when_no_body() -> None:
    assert summarize(_event(kind="state", payload={"unrelated": "x"})) == "state"


def test_summarize_scrubs_and_truncates() -> None:
    long_secret = "fix on 100.64.1.2 " + "x" * LOG_LINE_MAX
    line = summarize(_event(kind="log", payload={"note": long_secret}))
    assert len(line) == LOG_LINE_MAX
    assert "100.64" not in line and "<ip>" in line


def test_summarize_skips_blank_and_nonstring_values() -> None:
    # Empty/whitespace strings and non-strings are passed over for the
    # next priority key rather than surfaced as an empty body.
    ev = _event(kind="comms", payload={"goal": "   ", "summary": 42, "note": "real"})
    assert summarize(ev) == "comms: real"


# --- _payload (via summarize) ------------------------------------------


def test_payload_parses_json_string() -> None:
    assert summarize(_event(kind="comms", payload='{"note": "json body"}')) == "comms: json body"


def test_payload_wraps_unparseable_string() -> None:
    # A non-JSON payload string is wrapped under `_`, which is not a
    # summary key, so the line degrades to just the kind.
    assert summarize(_event(kind="comms", payload="not json")) == "comms"


def test_payload_handles_missing_payload() -> None:
    assert summarize({"kind": "comms", "author": "a", "created_at": "t"}) == "comms"


# --- compact_agent -----------------------------------------------------


def test_compact_agent_strips_prefix_pronoun_and_os() -> None:
    assert compact_agent("claude-linux-kai-server-ab12-she-her") == "kai-server-ab12"


def test_compact_agent_applies_host_aliases() -> None:
    assert compact_agent("claude-macos-kais-macbook-pro-hy85-she-her") == "macbook-hy85"
    assert compact_agent("claude-linux-kai-desktop-tower-zz99-they-them") == "tower-zz99"


def test_compact_agent_leaves_unprefixed_id_alone() -> None:
    assert compact_agent("tower-wsl-a581") == "tower-wsl-a581"


# --- status_for --------------------------------------------------------


def test_status_for_failure_words_win() -> None:
    # Failure detection beats is_last and done words.
    ev = _event(payload={"status": "request timeout, resolved later"})
    assert status_for(ev, is_last=True) == "failed"


def test_status_for_done_words() -> None:
    assert status_for(_event(payload={"outcome": "landed on main"}), is_last=False) == "completed"


def test_status_for_last_event_completes() -> None:
    assert status_for(_event(payload={"note": "still going"}), is_last=True) == "completed"


def test_status_for_default_working() -> None:
    assert status_for(_event(payload={"note": "in progress"}), is_last=False) == "working"


# --- channel_events_to_spans -------------------------------------------


def test_events_to_spans_sorts_drops_and_shapes() -> None:
    a = "claude-linux-a-11-she-her"
    b = "claude-linux-b-22-she-her"
    t = "2026-06-01T00:00:0"  # shared prefix; per-event seconds appended below
    events = [
        _event(kind="comms", author=b, created_at=f"{t}2Z", payload={"note": "second"}),
        _event(kind="state", author=a, created_at=f"{t}1Z", payload={"note": "roster"}),
        _event(kind="spec", author=a, created_at=f"{t}0Z", payload={"goal": "start"}),
    ]
    spans = channel_events_to_spans(events, "DWUW")

    # `state` heartbeat dropped; remaining two sorted by created_at.
    assert len(spans) == 2
    assert [s["name"] for s in spans] == ["channel.spec", "channel.comms"]

    first = spans[0]
    assert first["attributes"]["session"]["id"] == "DWUW"
    assert first["attributes"]["agent"] == {"id": "relay", "name": "o2r"}
    assert first["attributes"]["graph"]["node"]["parent_id"] == "a-11"
    assert first["attributes"]["o2r"]["message"]["text"] == "spec: start"
    # End is one second after start; start-time order drives the animation.
    assert first["startTime"] < first["endTime"]
    # Last span is marked completed by the is_last rule.
    assert spans[-1]["attributes"]["o2r"]["task"]["state"] == "completed"


def test_events_to_spans_can_keep_all_kinds() -> None:
    events = [_event(kind="state", payload={"note": "roster"})]
    assert channel_events_to_spans(events, "X", drop_kinds=frozenset()) == channel_events_to_spans(
        events, "X", drop_kinds=frozenset()
    )
    assert len(channel_events_to_spans(events, "X", drop_kinds=frozenset())) == 1
    assert channel_events_to_spans(events, "X") == []  # default drops `state`


def test_drop_kinds_default_is_state() -> None:
    assert DROP_KINDS == frozenset({"state"})


# --- assert_clean ------------------------------------------------------


def _span_with_text(text: str) -> dict[str, Any]:
    return {"attributes": {"o2r": {"message": {"text": text}}}}


def test_assert_clean_passes_on_scrubbed_text() -> None:
    assert_clean([_span_with_text("comms: fix landed on <host>")])  # no raise


def test_assert_clean_raises_on_leaked_ip() -> None:
    with pytest.raises(ValueError, match="sanitize gate failed"):
        assert_clean([_span_with_text("comms: ssh 100.64.1.2")])


def test_assert_clean_raises_on_leaked_host() -> None:
    with pytest.raises(ValueError, match=r"tailabc\.ts\.net"):
        assert_clean([_span_with_text("ssh kai-server.tailabc.ts.net")])
