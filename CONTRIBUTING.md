# Contributing to Caliper

Thanks for helping sharpen Caliper. Contributions stay small, evidence-backed, and free of hype or bloat.

## What Makes a Good Contribution

- **One crisp rule beats a page of advice.** Every addition should change how an agent actually designs, writes, or audits UI.
- **No overlapping triggers.** Add to an existing module under `skills/caliper-design/` unless the topic is genuinely distinct (e.g., a new top-level pack such as `caliper-security/`).
- **Keep `SKILL.md` concise.** Follow progressive disclosure (target under 500 lines per `SKILL.md`); put large lookup tables or scripts in companion files.
- **Respect licensing.** Do not paste third-party skill files verbatim. Cite influences in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- **Verify contrast claims.** Any new color example in docs or templates must pass `check_hig.py` (`>= 4.5:1` normal text, `>= 3.0:1` large text / UI icons).

## Local Validation (Required Before PR)

Run the exact checks enforced by GitHub Actions:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

## Skill Frontmatter Rules

Every `SKILL.md` must follow the open Agent Skills specification:

- UTF-8 without BOM; starts with `---`.
- `name`: lowercase `[a-z0-9-]`, max 64 characters, **must match** its parent directory name.
- `description`: max 1,024 characters; clearly states *what* it does and *when* to trigger it.
- All relative Markdown links must point to files that exist in this repository.

## Pull Request Workflow

1. Fork or branch from `main` using a descriptive branch name (`feat/...`, `fix/...`, `docs/...`).
2. Keep edits minimal and focused on one goal.
3. Run both validation commands above and include the output in your PR description.
4. Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `ci:`, `chore:`).
