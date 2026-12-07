# Contributing to nodus-state

## Setup

```bash
git clone https://github.com/Masterplanner25/nodus-state.git
cd nodus-state
pip install -e ".[dev]"
```

## Running tests

```bash
pytest tests/ -q
```

## Code style

- Python 3.11+
- Zero required external dependencies (stdlib only)
- Type hints on all public functions and classes

## Changing a persisted format

`SessionKey` strings, `WaitCondition` dicts and `ResumeSpec` JSON are stored by
other packages and read back later. nodus-session keys its sessions by
`SessionKey.to_string()`. Read [Compatibility](README.md#compatibility) in the
README before changing any of them, keep the round-trip tests passing, and say in
the PR and the CHANGELOG what existing stored data needs.

## Submitting changes

`main` is protected. Every change goes through a pull request, including the
maintainer's.

1. Fork the repo, or create a branch from `main`.
2. Add tests for any new behaviour.
3. Add an entry under `## [Unreleased]` in `CHANGELOG.md`, in the same PR.
4. Open a pull request saying what changes and why.
5. CI (`.github/workflows/ci.yml`) runs two jobs:
   - **`test`**:
     - pytest on Python 3.11, 3.12 and 3.13;
     - builds the wheel and sdist and checks them with `twine check`;
     - installs the wheel and runs `.github/wheel_smoke.py`: every Python block in
       the README, and checks on the persisted formats.
   - **`dependents`**: nodus-session's and nodus-router's suites against your
     branch.

   The PR can merge only when `test` passes and the branch is up to date with
   `main`. Use "Update branch" on the PR if it falls behind. `dependents` isn't
   required, but a failure there means session identity changed downstream.
