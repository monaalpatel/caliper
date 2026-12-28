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
