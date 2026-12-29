# Web UI detector and evidence

Caliper Audit can use Impeccable's local detector for named source findings. Install the optional CLI where your project tools live. This integration was tested with `impeccable@4.13.22` (engine `0.1.57`). The adapter only invokes an installed executable, uses local targets, and opts out of account sync and telemetry. Review and pin the CLI in CI.

Run these commands from the project directory, using the path to the Caliper skill:

```sh
python /path/to/caliper-audit/check_ui.py rules
python /path/to/caliper-audit/check_ui.py scan src/pages/SignIn.tsx src/styles
python /path/to/caliper-audit/check_ui.py scan --changed --show-suppressed
```

Place global `--cli PATH` and `--root PROJECT` before the command, and scan options before paths. Use `--scope type` or `--scope layout` for a narrower review. The installed rule catalog provides named IDs, descriptions, severity and available scopes. Native Impeccable also supports GitHub annotations, SARIF and GitLab Code Quality output.

- **Exit 0** means the scan completed with no blocking detector findings. Read `status` to distinguish `clean` and `advisory`.
- **Exit 1** means active detector findings or unused inline directives. See `findings` and `unused_inline_ignores`.
- **Exit 2** means incomplete coverage or invalid invocation. Report the error and pursue manual verification.

Findings retain the upstream rule ID (`antipattern`), source file, line, severity, snippet and explanation. Record the revision, targets, rule ID and detector version with review evidence. Compare the same targets and settings before and after changes. When reviewing changed files, identify existing findings separately from regressions using that baseline.

## Review exceptions

Require a narrow inline directive, one named rule and a reason grounded in the product decision. For example, a CSS comment directly above a deliberately branded effect can use `/* impeccable-disable-next-line gradient-text: approved wordmark treatment */`. Prefer file/value-scoped upstream configuration for recurring brand or generated-code exceptions. Run `impeccable ignores list` in the target project to review merged, shared and local ignores alongside the result. Caliper reports unused inline waivers on every scan where the upstream rule is applicable.

`--show-suppressed` repeats the scan with inline directives disabled and reports the difference, including advisory findings, in `suppressed_inline`. Both passes apply the same project configuration and scope. Config-level ignores still apply; review them in the upstream config. Without this option `suppressed_inline` is null. Run on stable source to keep the comparison meaningful.

## Confirm the impact

Use `.caliper/DESIGN.md` (fallback `DESIGN.md`) to judge product intent and [Caliper's token workflow](../../caliper-systems/references/design-tokens.md) to check the project contract. Impeccable separately discovers its own design-system inputs. The adapter leaves those paths and rules to Impeccable.

Use the detector on supported web source. The upstream JSON records findings rather than a file inventory. An empty result can include skipped inputs, so specify the web files or source directory you intend to review and verify project extension and ignore settings. Browser-dependent rules need a rendered pass. In the real interaction, check the relevant narrow and wide layouts, themes, keyboard focus, loading, empty, error and recovery states. Check contrast and targets with [check_hig.py](../check_hig.py) and use the project's browser tools for computed styles, clipping, accessible names and behavior. For native UI use the [platform audit](./platform-audit.md).

Treat scanner severity as metadata. Rank verified issues by user impact: task blockers and data loss first, material friction or inaccessible alternatives next, then local polish. A popular brand font or an unusual motion curve may be intentional. When removing visual embellishment or replacing components, exercise the same actions before and after, checking links, form submission, navigation, keyboard behavior and error recovery. For a substantial markup refactor, Impeccable also offers `impeccable detect --before <target>` and `impeccable detect --kept <target>` to inventory and compare markup wiring. Run those explicitly on a scoped checkout because the baseline command writes an inventory. Keep specific evidence for each fixed or accepted finding.

[Impeccable detector](https://impeccable.style/docs/detector) · [Impeccable configuration](https://impeccable.style/docs/config)
