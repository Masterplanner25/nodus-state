"""Smoke-test the installed wheel. Run by CI from /tmp, so the checkout can't
shadow it; the README path is passed as the first argument.

Checks py.typed and LICENSE ship and nothing is required at runtime, runs
every ```python block in the README against the installed package, and pins
the formats that other packages persist and read back: SessionKey strings
(session identity for nodus-session and nodus-router), WaitCondition dicts and
ResumeSpec JSON. A change to one of these strands stored data.
"""
import contextlib
import importlib.metadata
import importlib.resources
import io
import re
import sys
from datetime import datetime, timezone

import nodus_state
from nodus_state import ResumeSpec, SessionKey, WaitCondition, spec_from_json, spec_to_json

assert "/tmp/wheel-venv/" in nodus_state.__file__, nodus_state.__file__
assert importlib.resources.files("nodus_state").joinpath("py.typed").is_file(), "py.typed missing"
assert any(f.name == "LICENSE" for f in importlib.metadata.files("nodus-state")), "LICENSE missing"
requires = [r for r in (importlib.metadata.requires("nodus-state") or []) if "extra ==" not in r]
assert requires == [], f"runtime dependencies declared: {requires}"

# Every Python block in the README runs. Each gets a fresh namespace.
readme = open(sys.argv[1], encoding="utf-8").read()
blocks = re.findall(r"```python\n(.*?)```", readme, flags=re.DOTALL)
assert len(blocks) >= 6, f"expected the README's examples, found {len(blocks)} blocks"
for i, block in enumerate(blocks, 1):
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(block, f"README block {i}", "exec"), {})

# Persisted formats.
for key, text in [
    (SessionKey("a", channel="slack", peer="U1"), "a!channel:slack!peer:U1"),
    (SessionKey("a", channel="slack", thread="t9"), "a!channel:slack!thread:t9"),
    (SessionKey("a", channel="slack"), "a!channel:slack"),
    (SessionKey("a"), "a!main"),
]:
    assert key.to_string() == text, (key, key.to_string())
    assert SessionKey.from_string(text) == key, text

wait = WaitCondition.for_time(datetime(2030, 1, 1, tzinfo=timezone.utc))
assert WaitCondition.from_dict(wait.to_dict()) == wait
spec = ResumeSpec(handler="eu", eu_id="eu-1", tenant_id="t1", run_id="r1")
assert spec_from_json(spec_to_json(spec)) == spec

print("ok", len(blocks), "README blocks,", nodus_state.__file__)
