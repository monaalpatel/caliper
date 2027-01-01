"""Standalone-install smoke tests for Caliper skill packs.

Simulates installing Caliper's ``skills/`` directory outside the full Git
checkout (as ``npx skills add`` and manual skill copies do) and checks:
  1. All 3 top-level routers exist with valid <= 1,024-char descriptions.
  2. Router descriptions include stack-agnostic trigger terms so agents reach
     the right nested modules even when an installer only registers routers.
  3. Zero relative Markdown links inside ``skills/`` escape ``skills/``.
  4. Zero ``python3 skills/...`` repo-root-assumed paths remain in ``skills/``.
"""

from __future__ import annotations

from pathlib import Path
import re
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS_SRC = ROOT / "skills"
ROUTERS = ("caliper-design", "caliper-backend", "caliper-security")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def _frontmatter_description(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{skill_md}: missing frontmatter"
    end = text.find("\n---\n", 4)
    assert end != -1, f"{skill_md}: unclosed frontmatter"
    for line in text[4:end].splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    raise AssertionError(f"{skill_md}: missing description")


class SkillInstallSmokeTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.installed = Path(self._tmp.name) / "skills"
        shutil.copytree(SKILLS_SRC, self.installed)

    def test_routers_have_valid_descriptions_and_stack_agnostic_triggers(self) -> None:
        expected_terms = {
            "caliper-design": ("apple hig", "motion", "copy", "audit", "contrast", "token", "prototyp"),
            "caliper-backend": (
                "api",
                "database",
                "migration",
                "transaction",
                "debugging",
                "node",
                "python",
                "rust",
                "c/c++",
                "review",
            ),
            "caliper-security": ("owasp", "crypto", "stride", "pre-push", "check_prepush.py", "check_security.py"),
        }
        for router in ROUTERS:
            skill_md = self.installed / router / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"missing router: {router}")
            desc = _frontmatter_description(skill_md)
            self.assertLessEqual(len(desc), 1024, f"{router} description exceeds 1024 chars")
            lowered = desc.lower()
            for term in expected_terms[router]:
                self.assertIn(term, lowered, f"{router} description missing trigger term: {term!r}")

    def test_no_relative_links_escape_installed_skills_dir(self) -> None:
        escaped: list[str] = []
        for md in sorted(self.installed.rglob("*.md")):
            text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
            for target in LINK_RE.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = target.split("#", 1)[0].split("?", 1)[0]
                if not target_path:
                    continue
                resolved = (md.parent / target_path).resolve()
                if self.installed not in resolved.parents and resolved != self.installed:
                    escaped.append(f"{md.relative_to(self.installed)} -> {target}")
                elif not resolved.exists():
                    escaped.append(f"{md.relative_to(self.installed)} -> missing {target}")
        self.assertEqual(escaped, [], f"Links broken in standalone install: {escaped}")

    def test_cross_pillar_links_are_explicitly_tracked(self) -> None:
        """Keep pillar dependencies visible so single-pillar installs stay honest."""
        expected_cross_pillar = {
            "caliper-design": {
                ("caliper-design/caliper-copy/SKILL.md", "caliper-backend"),
            },
            "caliper-backend": set(),
            "caliper-security": {
                ("caliper-security/caliper-crypto/SKILL.md", "caliper-backend"),
                ("caliper-security/caliper-overwatch/SKILL.md", "caliper-backend"),
                ("caliper-security/caliper-overwatch/SKILL.md", "caliper-design"),
                ("caliper-security/caliper-preprod/SKILL.md", "caliper-backend"),
                ("caliper-security/caliper-preprod/SKILL.md", "caliper-design"),
            },
        }
        actual: dict[str, set[tuple[str, str]]] = {r: set() for r in ROUTERS}
        for router in ROUTERS:
            for md in sorted((self.installed / router).rglob("*.md")):
                text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
                for target in LINK_RE.findall(text):
                    if target.startswith(("http://", "https://", "mailto:", "#")):
                        continue
                    target_path = target.split("#", 1)[0].split("?", 1)[0]
                    if not target_path:
                        continue
                    resolved = (md.parent / target_path).resolve()
                    try:
                        rel = resolved.relative_to(self.installed)
                    except ValueError:
                        continue
                    if rel.parts and rel.parts[0] in ROUTERS and rel.parts[0] != router:
                        actual[router].add((md.relative_to(self.installed).as_posix(), rel.parts[0]))
        self.assertEqual(actual, expected_cross_pillar)

    def test_no_repo_relative_python_skill_paths(self) -> None:
        hits: list[str] = []
        for md in sorted(self.installed.rglob("*.md")):
            for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                if "python3 skills/" in line:
                    hits.append(f"{md.relative_to(self.installed)}:{lineno}: {line.strip()}")
        self.assertEqual(hits, [], f"Repo-relative script paths break after install: {hits}")


if __name__ == "__main__":
    unittest.main()
