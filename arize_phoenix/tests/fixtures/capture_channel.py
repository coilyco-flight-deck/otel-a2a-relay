"""Freeze a live Agent Channel into a public-safe span fixture.

Pulls one channel's event log via the `o2r` CLI, projects it onto the
topology span shape (channels.channel_events_to_spans), runs the scrub
gate, and writes the *sanitized spans* to tests/fixtures/real_runs/.

We freeze the sanitized spans, never the raw events: the raw log carries
tailnet IPs and host FQDNs and must not reach git. Re-freeze a newer run
with `make channel-capture` (defaults to the DWUW hero run).

    cd arize_phoenix && uv run python -m tests.fixtures.capture_channel [CHANNEL_ID]
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from otel_a2a_relay_arize_phoenix.channels import assert_clean, channel_events_to_spans

DEFAULT_CHANNEL = "DWUW"
FIXTURE_DIR = Path(__file__).resolve().parent / "real_runs"


def fetch_events(channel_id: str) -> list[dict[str, Any]]:
    """`o2r channel events <id>` -> parsed JSON array (newest first)."""
    proc = subprocess.run(
        ["o2r", "channel", "events", channel_id],
        capture_output=True,
        text=True,
        check=True,
    )
    events: list[dict[str, Any]] = json.loads(proc.stdout)
    return events


def main() -> int:
    channel_id = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CHANNEL
    events = fetch_events(channel_id)
    spans = channel_events_to_spans(events, channel_id)
    assert_clean(spans)  # hard gate: no IP / tailnet host on screen

    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    out = FIXTURE_DIR / f"{channel_id.lower()}.json"
    out.write_text(json.dumps({"session_id": channel_id, "spans": spans}, indent=2) + "\n")

    leaves = sorted({s["attributes"]["graph"]["node"]["parent_id"] for s in spans})
    print(f"wrote {out.relative_to(Path.cwd())}  events={len(events)}  agents={len(leaves)}")
    print("  on-screen log lines:")
    for s in spans:
        print(f"    {s['attributes']['o2r']['message']['text']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
