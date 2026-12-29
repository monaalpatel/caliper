from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "skills" / "caliper-design" / "caliper-audit" / "check_hig.py"

_spec = importlib.util.spec_from_file_location("check_hig", CHECKER)
assert _spec and _spec.loader
check_hig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_hig)


class TestCheckHig(unittest.TestCase):
    def test_shorthand_hex_matches_full_hex(self) -> None:
        self.assertAlmostEqual(
            check_hig.contrast_ratio("#000", "#fff"),
            check_hig.contrast_ratio("#000000", "#FFFFFF"),
            places=6,
        )
        self.assertAlmostEqual(check_hig.contrast_ratio("#000000", "#FFFFFF"), 21.0, places=2)

    def test_symmetry(self) -> None:
        self.assertAlmostEqual(
            check_hig.contrast_ratio("#0D6E67", "#FAF8F5"),
            check_hig.contrast_ratio("#FAF8F5", "#0D6E67"),
            places=6,
        )

    def test_normal_vs_large_threshold(self) -> None:
        ok_normal, ratio, _ = check_hig.check_contrast("#D4534A", "#FAF8F5", large=False)
        ok_large, _, _ = check_hig.check_contrast("#D4534A", "#FAF8F5", large=True)
        self.assertFalse(ok_normal)
        self.assertTrue(ok_large)
        self.assertGreater(ratio, 3.0)
        self.assertLess(ratio, 4.5)

    def test_invalid_hex_raises(self) -> None:
        with self.assertRaises(ValueError):
            check_hig.contrast_ratio("not-a-color", "#FFFFFF")

    def test_target_bounds(self) -> None:
        self.assertTrue(check_hig.check_target(44, 44))
        self.assertTrue(check_hig.check_target(120, 48))
        self.assertFalse(check_hig.check_target(43.9, 44))
        self.assertFalse(check_hig.check_target(44, 32))

    def test_apple_profiles_distinguish_default_and_minimum_sizes(self) -> None:
        for platform, target, minimum in (
            ("ios", 44, 28), ("ipados", 44, 28), ("macos", 28, 20),
            ("watchos", 44, 28), ("tvos", 66, 56), ("visionos", 60, 28),
        ):
            with self.subTest(platform=platform):
                measured = check_hig.measure_target(target, target, platform)
                self.assertEqual((measured["target"], measured["minimum"]), (target, minimum))
                self.assertEqual(measured["unit"], "pt")
                self.assertTrue(measured["pass"])
                self.assertEqual(check_hig.measure_target(target, minimum, platform)["classification"],
                                 "below-target")
                self.assertEqual(check_hig.measure_target(minimum - 0.1, target, platform)["classification"],
                                 "below-minimum")

    def test_explicit_platform_cli_uses_the_selected_source_and_units(self) -> None:
        for platform, code, unit in (("macos", 0, "pt"), ("ios", 1, "pt"), ("web", 1, "CSS px")):
            with self.subTest(platform=platform):
                result = subprocess.run(
                    [sys.executable, str(CHECKER), "target", "32", "32", "--platform", platform],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, code)
                row = json.loads(result.stdout)
                self.assertEqual(row["classification"], "meets-target" if code == 0 else "below-target")
                self.assertEqual(row["unit"], unit)
                self.assertIn("w3.org" if platform == "web" else "developer.apple.com", row["source"])
                if platform == "web":
                    self.assertIsNone(row["minimum"])

    def test_details_keep_passes_and_failures_and_reject_unknown_platform(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            batch = Path(directory) / "platforms.json"
            checks = [
                {"type": "target", "name": "Save", "w": 32, "h": 32, "platform": "macos"},
                {"type": "target", "name": "Save", "w": 32, "h": 32, "platform": "ios"},
                {"type": "contrast", "name": "Label", "fg": "#000", "bg": "#fff"},
            ]
            command = [sys.executable, str(CHECKER), "batch", str(batch), "--details"]
            batch.write_text(json.dumps({"checks": checks}), encoding="utf-8")
            report = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(report.returncode, 1)
            rows = json.loads(report.stdout)["results"]
            self.assertEqual([row["pass"] for row in rows], [True, False, True])
            self.assertTrue(all(row["source"].startswith("https://") for row in rows))

            checks[0]["platform"] = "unknown"
            batch.write_text(json.dumps({"checks": checks}), encoding="utf-8")
            report = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(report.returncode, 2)
            self.assertEqual(report.stdout, "")
            self.assertIn("Unknown target platform", report.stderr)

    def test_batch_requires_a_nonempty_checks_array(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            batch_path = Path(directory) / "audit.json"
            for payload in ({}, {"checks": []}, {"checks": None}, {"checks": {}}, []):
                with self.subTest(payload=payload):
                    batch_path.write_text(json.dumps(payload), encoding="utf-8")
                    proc = subprocess.run(
                        [sys.executable, str(CHECKER), "batch", str(batch_path)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(proc.returncode, 2)
                    self.assertEqual(proc.stdout, "")
                    self.assertIn("nonempty 'checks' array", proc.stderr)

    def test_batch_scorecard_cli(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(
                {
                    "checks": [
                        {"type": "contrast", "name": "body", "fg": "#111318", "bg": "#FFFFFF"},
                        {"type": "contrast", "name": "bad-muted", "fg": "#8E8E93", "bg": "#FFFFFF"},
                        {"type": "target", "name": "close-btn", "w": 32, "h": 32},
                        {"type": "target", "name": "cta", "w": 160, "h": 44},
                    ]
                },
                tmp,
            )
            tmp_path = Path(tmp.name)
        try:
            proc = subprocess.run(
                [sys.executable, str(CHECKER), "batch", str(tmp_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["score"], 80)
            self.assertEqual(payload["checked"], 4)
            self.assertEqual(len(payload["violations"]), 2)
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
