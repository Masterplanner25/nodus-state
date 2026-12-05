# nodus-state — Claude instructions

## What this is, and where it sits

The shared vocabulary for execution state: status constants (`FlowStatus`, `UnitStatus`,
`AgentStatus`, `UnitType`, `WaitType`, `EnvelopeStatus`), `WaitCondition`, `ResumeSpec` and
its callback-builder registry, the `success`/`error`/`unified` envelope builders,
`ExecutionContext`/`ExecutionResult`, execution-record builders, and `SessionKey`.
Published to **PyPI** as `nodus-state`. Pure stdlib, no required dependencies.

How it relates to Nodus:

- It does **not** depend on `nodus-lang` and is **not** a registered dependent (not in
  `tools/nodus_lang_dependents.json` in `C:\dev\Coding Language`).
- **nodus-session builds on it**: `nodus_session/entry.py` imports `SessionKey` from here
  (optional, the `nodus-session[nodus-state]` extra) and re-exports it, and nodus-router
  takes it from nodus-session. See the rule on `SessionKey` below.
- nodus-sdk lists it in its `[agent]` and `[workflow]` extras.

## Running and testing

```powershell
cd C:\dev\nodus-state
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
```

The language's `.venv` has this package installed editable. **There is no CI in this
repo**: a local run is the only check before merge. Ruff is not configured and runs
nowhere; `ruff check .` currently reports unused imports in `tests/`.

## Rules

- **`SessionKey`'s string form is shared with two other packages, and both carry a
  fallback copy of the class** for when this package is absent: nodus-session
  (`nodus_session/entry.py`) and nodus-router (`nodus_router/resolver.py`). nodus-session's
  copy does not agree with this one: with nodus-session installed and nodus-state not, a
  router match for agent `a` on channel `slack`, peer `U1` gives `to_string()` == `"a"`,
  where this package gives `"a!channel:slack!peer:U1"`. A change to the format here has to be
  checked against both copies, and the existing divergence is a defect, not a reference.
- `SessionKey` strings, `WaitCondition.to_dict()` and `spec_to_json(ResumeSpec)` are
  meant to be persisted and read back (`spec_from_json` → `build_callback_from_spec`), so a
  change to any of those formats can strand stored data. Keep the round-trip tests passing
  and treat a format change as breaking.
- `register_resume_callback_builder` writes a module-level dict,
  `_RESUME_CALLBACK_BUILDERS`. A test that registers a builder leaves it registered for
  every later test; `tests/test_resume.py` imports the dict to isolate itself.

## Version: one place

`pyproject.toml` (`version =`). There is no `__version__` and no test pins it. `README.md`
and `llms.txt` carry a status line naming the version; update them when releasing.

## Release

Published on PyPI by hand; no tags or GitHub releases exist for past versions.

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] - date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Clear `dist/` (it holds older builds), then `python -m build` from a clean tree and
   `python -m twine check dist/*`.
4. `python -m twine upload dist/nodus_state-X.Y.Z*`. The account-scoped token lives in
   `~/.pypirc`. **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. Confirm with `python -m pip install nodus-state==X.Y.Z` in a fresh venv. PyPI's JSON API
   and simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`**, and merging requires a PR. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge, even
  after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
