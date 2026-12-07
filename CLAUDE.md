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
  (a required dependency since nodus-session 0.1.1) and re-exports it, and nodus-router
  takes it from nodus-session. See the rule on `SessionKey` below.
- nodus-sdk lists it in its `[agent]` and `[workflow]` extras.

## Running and testing

```powershell
cd C:\dev\nodus-state
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
```

The language's `.venv` has this package installed editable. Ruff is not configured and
runs nowhere; `ruff check .` currently reports unused imports in `tests/`.

**CI** (`.github/workflows/ci.yml`, since 2026-12-06) has two jobs:
- **`test`**, the required status check on `main` (branches up to date, applied to
  admins). It runs:
  - pytest on Python 3.11, 3.12 and 3.13;
  - the build and `twine check`;
  - `.github/wheel_smoke.py` against the installed wheel, given the README's path. It
    **executes every ```python block in the README**, so a new README example is checked
    automatically and must run standalone. It also pins the persisted formats: the four
    `SessionKey` string forms, the `WaitCondition` dict round-trip, and the
    `ResumeSpec` JSON round-trip.

  If the job is renamed, the protection rule has to change with it.
- **`dependents`**, not required: nodus-session's and nodus-router's whole suites, both
  installed from their `main` branches, with this checkout installed last. Locally on
  2026-12-06: 30 and 34 passed.

## Rules

- **`SessionKey`'s string form is session identity for two other packages.**
  nodus-session's `InMemorySessionStore` keys entries by `to_string()`, and nodus-router
  builds its `RouteMatch.session_key` from it. Both used to carry a fallback copy of the
  class for when this package was absent, and nodus-session's dropped everything but
  `agent_id`, so every user of an agent shared a session (nodus-session#2). As of
  nodus-session 0.1.1 and nodus-router 0.2.0 both import this one; there is no other copy.
  A change to the format here changes session identity downstream.
- **A `peer` or `thread` needs a `channel`** (#3, after 0.1.0). Without a channel the
  string form is `"{agent_id}!main"`, which has no room for them, so through 0.1.0
  `SessionKey("a", peer="U1")` and `SessionKey("a", peer="U2")` were unequal but both
  serialised to `"a!main"`, and nodus-session gave both users one session.
  `__post_init__` now raises `ValueError` for that combination. The string format of
  every valid key is unchanged. Encoding the peer instead was rejected because it would
  change persisted session identity downstream.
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

Published on PyPI by hand. 0.1.0 has no tag or GitHub release; 0.2.0 (2026-12-06) is the
first tagged one.

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] - date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Build from a clean `git worktree` of the merged `main` into a scratch directory:
   `python -m build` → `python -m twine check`. Update the README and `llms.txt` status
   lines in the release PR.
4. `python -m twine upload dist/nodus_state-X.Y.Z*`. The account-scoped token lives in
   `~/.pypirc`. **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. Confirm with `python -m pip install nodus-state==X.Y.Z` in a fresh venv. PyPI's JSON API
   and simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`, and it is protected** (since 2026-12-06): a PR, the `test`
  check and an up-to-date branch are required, for admins too. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge, even
  after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
