# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-06

**`SessionKey` with a `peer` or `thread` but no `channel` now raises `ValueError`**
(#3). Such a key used to be accepted, but its string form dropped the peer, so it
collided with every other channel-less key of the same agent. Code that built one
must pass a `channel`. The string format of every valid key is unchanged, so stored
sessions are unaffected. Under the README's Compatibility rules, raising where it
was accepted makes the next release a minor (0.2.0).

### Fixed

- **#3: `SessionKey.to_string()` dropped `peer` and `thread` when `channel` was None,
  so distinct keys collided.** `SessionKey("a", peer="U1")`, `SessionKey("a",
  peer="U2")` and `SessionKey("a", thread="T1")` all compared unequal but all became
  `"a!main"`. nodus-session keys sessions by that string, so the users shared one
  transcript, the same class of bug as nodus-session#2. `__post_init__` now refuses a
  `peer` or `thread` without a `channel`, next to the existing check that refuses both.
  `from_string` goes through it too. Encoding them instead was the other option, but it
  would have changed the persisted format, and with it session identity in
  nodus-session and nodus-router.

### Added

- **`py.typed`.** The package already had type hints, but without this marker mypy
  and other type checkers ignored them in an installed copy.
- **PyPI metadata.** Adds Python 3.13 (CI runs 3.11–3.13), `Typing :: Typed`, and
  Changelog and Issues links. `license` is now the SPDX expression `"MIT"` rather than
  the deprecated `{ text = ... }` table.
- **README: "Compatibility" and "Development".** Lists the persisted formats other
  packages rely on (`SessionKey` strings, `WaitCondition` dicts, `ResumeSpec` JSON) and
  which changes break them.

## [0.1.0] - 2026-05-31

### Added
- `FlowStatus`, `UnitStatus`, `AgentStatus`, `UnitType`, `WaitType`, `EnvelopeStatus` status constants
- `WaitCondition` with `for_event()`, `for_time()`, `for_external()` factories and full JSON round-trip
- `ResumeSpec`, `spec_to_json`, `spec_from_json`, `register_resume_callback_builder`, `build_callback_from_spec`
- `success()`, `error()`, `unified()` envelope builders
- `ExecutionContext`, `ExecutionResult` pipeline context types
- `build_execution_record`, `record_from_flow_run`, `record_from_agent_run`, `record_from_job_log`
- `SessionKey` — typed session identifier with full string round-trip: `{agent_id}!main` with no channel, else `{agent_id}!channel:{channel}`, optionally followed by `!peer:{peer}` or `!thread:{thread}`
- Zero required dependencies — pure Python stdlib

[0.2.0]: https://github.com/Masterplanner25/nodus-state/releases/tag/v0.2.0
[0.1.0]: https://pypi.org/project/nodus-state/0.1.0/
