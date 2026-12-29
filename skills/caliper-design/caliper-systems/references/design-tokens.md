# Machine-Readable Design Tokens

Keep the design contract readable for people and use typed values where the project needs a stable token. Caliper reads `.caliper/DESIGN.md` first, then root `DESIGN.md` if the Caliper file is absent. The first file found is authoritative. Tooling uses the same precedence and keeps legacy Markdown tables, project direction, voice, and learned rules readable. It never guesses values from a prose table.

## Adopt Structured Tokens

1. Read the live theme source and check the browser or native surface. Resolve ambiguous legacy table cells and preserve any intentional difference between a decorative color and a text color.
2. Add [Google DESIGN.md alpha front matter](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md) or interleaved YAML to the same contract. Use the [Caliper starter](../../templates/DESIGN.md) for a small set of colors, typography, spacing and radii. The starter uses JSON syntax inside YAML so Caliper can also inspect its defaults with Python's standard library.
3. Add names by role, such as `colors.light.bg` and `colors.dark.bg`. References such as `"{colors.palette.ink}"` reuse a value. Keep the prose for meaning, constraints and rationale. Once migrated, point old numeric tables at the token definitions or remove their duplicate values after confirming parity.
4. Keep theme switching in the application. Connect the generated variables to existing CSS names at the theme boundary, or generate an equivalent mapping through the framework's theme API. Nested light and dark groups produce named tokens. They do not change scope or select an appearance automatically.

## Check and Export

The optional [Caliper adapter](../design_tokens.py) uses a separately installed Google CLI. It accepts a project directory or an explicit design file. The commands below assume an executable `design.md` on the path. A local install of the tested `@google/design.md@0.5.0` can also be passed with `--cli PATH`.

```sh
python3 skills/caliper-design/caliper-systems/design_tokens.py check /path/to/project
python3 skills/caliper-design/caliper-systems/design_tokens.py export /path/to/project \
  --require color.light.bg --format css-vars > generated-tokens.css
```

- Check reports `prose` for a legacy contract without invoking Google, and `structured` with Google's findings for a token document. Export needs a structured section and runs lint before emitting anything. Exit 1 flags findings or required tokens missing from the export. Exit 2 indicates missing inputs, tooling, or an unsupported export.
- Use `dtcg` for structured JSON, `css-vars` for plain CSS, or the Tailwind v3 JSON and v4 CSS formats when the app already uses them. Keep the validator in the build step before publishing a generated file.
- Pass repeatable `--require` checks for exported tokens your consumers depend on. The supported paths are DTCG keys, such as `color.light.bg` (singular `color`). This catches omissions from the actual export, including a broken primitive reference that Google CLI 0.5.0 can silently omit. Use ordinary lint findings for the rules it already covers.
- Retest the target surface with the generated artifact, including light and dark when the application supports both. Run the existing contrast checker on actual text and background pairs. A successful export confirms serialization and selected token presence, and a rendered check confirms the consumer uses the values.

Example adapter at the CSS boundary:

```css
:root { --bg: var(--color-light-bg); }
[data-theme="dark"] { --bg: var(--color-dark-bg); }
```
