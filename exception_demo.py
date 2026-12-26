"""Exercise the real policy with synthetic registry data. No build output."""
import io
import json
from contextlib import redirect_stderr
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(sys.argv[1]).resolve(strict=True)))
from approvals import parse
from gate import Quarantined
from registry import inspect

digest = "sha256:" + "a" * 64
start = datetime(2025, 1, 1, 12, tzinfo=timezone.utc)
sample = Path(sys.argv[1], "examples", "exceptions.toml").read_text()
entries = parse(sample)


def exercise(label, approvals, expected, resolved=digest, now=start):
    audit = io.StringIO()
    with patch("ghcr.resolve", return_value=("example", "app", resolved)), \
            patch("ghcr.published_at", return_value=start), \
            patch("ghcr.datetime") as clock, redirect_stderr(audit):
        clock.now.return_value = now
        try:
            pins = inspect("FROM ghcr.io/example/app:v1", {"ghcr.io": "quarantine"},
                           None, approvals)
        except Quarantined:
            if expected or audit.getvalue():
                raise
            print("BLOCK", label)
            return
    event = json.loads(audit.getvalue())
    if (not expected or pins != ["ghcr.io/example/app@" + digest]
            or event["event"] != "quarantine_waived" or event["digest"] != digest
            or event["ticket"] != "SEC-1234"):
        raise RuntimeError(label)
    print("WAIVER", label, audit.getvalue().strip())


exercise("no waiver", {}, False)
exercise("exact match", entries, True)
exercise("tag moved", entries, False, resolved="sha256:" + "b"*64)
exercise("expired", entries, False, now=start + timedelta(hours=12))
