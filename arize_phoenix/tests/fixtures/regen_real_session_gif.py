"""Render the real-run topology GIF from the frozen channel fixture.

`make gif-real-update` invokes this. It reads the sanitized spans frozen
by `capture_channel` and writes `assets/real-session-topology.gif` - the
README's real-data hero, animated from an actual multi-agent o2r run.

Deterministic: the fixture is frozen, so the bytes are reproducible in CI
the same way the synthetic baseline is.
"""

from __future__ import annotations

import json
from pathlib import Path

from otel_a2a_relay_arize_phoenix.channels import assert_clean
from otel_a2a_relay_arize_phoenix.viz import render_session

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "real_runs" / "dwuw.json"
OUT = REPO_ROOT.parent / "assets" / "real-session-topology.gif"


def main() -> int:
    data = json.loads(FIXTURE.read_text())
    spans = data["spans"]
    assert_clean(spans)  # never render unsanitized text, even from a fixture
    session = render_session(spans, data["session_id"], OUT)
    print(
        f"wrote {OUT}  hub={session.hub}  leaves={len(session.leaves)}  "
        f"spans={session.span_count}  hops={len(session.hops)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
