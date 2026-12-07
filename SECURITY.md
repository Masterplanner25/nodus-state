# Security Policy

## Supported versions

Fixes go into a new release of the latest minor version. They are not backported.

| Version | Supported |
|---|---|
| 0.2.x | Yes |
| 0.1.x | No: a `SessionKey` with a `peer` or `thread` but no `channel` serialises like every other channel-less key, so distinct users can share one session (#3) |

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Report privately to: **shawnknight@the-master-plan.com**

Include a description, steps to reproduce, and potential impact.
You will receive a response within 72 hours.
