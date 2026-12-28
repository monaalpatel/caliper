# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `1.x` | Yes |

## Scope

Caliper consists of Markdown skill guidance, SVG assets, and zero-dependency Python 3 utilities (`scripts/validate.py`, `skills/caliper-design/caliper-audit/check_hig.py`). It makes **no network requests**, stores **no credentials**, and executes **no external shell commands**.

## Reporting a Vulnerability

If you discover a security issue — such as unsafe script handling, malicious prompt injection inside a skill, or a supply-chain issue in GitHub Actions — please **do not** open a public issue.

1. Use GitHub's **Report a vulnerability** tab (**Security → Advisories → Report a vulnerability**) on this repository.
2. Include the affected file path, reproduction steps, and potential impact.
3. Expect an acknowledgment within 7 days.
