"""Compatibility and failure behavior for the optional token CLI bridge."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "skills/caliper-design/caliper-systems/design_tokens.py"
SPEC = importlib.util.spec_from_file_location("design_tokens", TOOL)
assert SPEC and SPEC.loader
design_tokens = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(design_tokens)


class DesignTokenTests(unittest.TestCase):
    def cli(self, *args: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = design_tokens.main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_legacy_local_contract_keeps_precedence_and_needs_no_google_cli(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "DESIGN.md").write_text("---\nname: Root\n---\n")
            local = root / ".caliper" / "DESIGN.md"
            local.parent.mkdir()
            prose = "# Design\n\n| Token | Light | Dark |\n\n## Learned Design Rules\nKeep handoff visible.\n"
            local.write_text(prose)
            with patch.object(design_tokens, "google") as google:
                code, output, _ = self.cli("check", directory)
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(output), {"document": str(local), "mode": "prose", "lint": None})
                code, output, error = self.cli("export", directory)
                self.assertEqual(code, 2)
                self.assertEqual(output, "")
                self.assertIn("prose only", error)
                google.assert_not_called()
            self.assertEqual(local.read_text(), prose)

    def test_root_fallback_and_verified_structured_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            document = root / "DESIGN.md"
            document.write_text("---\nname: Root\n---\n")
            lint = subprocess.CompletedProcess([], 0, '{"summary":{"errors":0}}', "")
            exported = subprocess.CompletedProcess([], 0, ':root { --color-primary: #123456; }\n', "")
            with patch.object(design_tokens, "google", side_effect=[lint, exported]) as google:
                code, output, error = self.cli("export", directory, "--format", "css-vars")
            self.assertEqual((code, output, error), (0, exported.stdout, ""))
            self.assertEqual([call.args for call in google.call_args_list], [
                ("design.md", "lint", document, "json"), ("design.md", "export", document, "css-vars"),
            ])

    def test_failed_lint_does_not_export_or_fall_back(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "DESIGN.md").write_text("# Legacy root\n")
            document = root / ".caliper" / "DESIGN.md"
            document.parent.mkdir()
            document.write_text('# Local\n\n```yaml\ncolors: {}\n```\n')
            lint = subprocess.CompletedProcess([], 1, '{"summary":{"errors":1},"findings":[{"rule":"broken-ref"}]}', "")
            with patch.object(design_tokens, "google", return_value=lint) as google:
                code, output, error = self.cli("export", directory)
            self.assertEqual((code, output), (1, ""))
            self.assertEqual(json.loads(error)["document"], str(document))
            google.assert_called_once_with("design.md", "lint", document, "json")

    def test_required_token_must_survive_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "DESIGN.md"
            document.write_text("---\nname: Design\n---\n")
            lint = subprocess.CompletedProcess([], 0, '{"summary":{"errors":0}}', "")
            exported = subprocess.CompletedProcess([], 0, '{"color":{"light":{}}}', "")
            with patch.object(design_tokens, "google", side_effect=[lint, exported]) as google:
                code, output, error = self.cli("export", str(document), "--format", "css-vars",
                                               "--require", "color.light.bg")
            self.assertEqual((code, output), (1, ""))
            self.assertEqual(json.loads(error)["required_tokens"],
                             {"checked": True, "missing": ["color.light.bg"]})
            self.assertEqual([call.args[-1] for call in google.call_args_list], ["json", "dtcg"])

    def test_unavailable_optional_cli_returns_a_setup_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "DESIGN.md"
            document.write_text("---\nname: Design\n---\n")
            code, output, error = self.cli("check", str(document), "--cli", str(document.parent / "absent"))
            self.assertEqual((code, output), (2, ""))
            self.assertIn("@google/design.md", error)
