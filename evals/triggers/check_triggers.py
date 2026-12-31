#!/usr/bin/env python3
"""Offline router description-coverage check (no model call).

Verifies that every positive case's required trigger terms appear in its
expected router's frontmatter description and that the expected module exists.
It does NOT read or evaluate prompt text with a model — use a live runner
(``claude plugin eval`` or ``evals/skillsbench/run.py``) to measure actual
routing accuracy and false-positive/over-trigger rates.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = ROOT / "skills"
ROUTERS = ("caliper-design", "caliper-backend", "caliper-security")
EXPLICIT_TOOLS = ("check_hig.py", "check_security.py", "check_prepush.py")


def load_router_descriptions(skills_dir: Path = SKILLS_DIR) -> dict[str, str]:
    descriptions: dict[str, str] = {}
    for router in ROUTERS:
        skill_md = skills_dir / router / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            raise ValueError(f"{router}: missing frontmatter")
        end = text.find("\n---\n", 4)
        if end == -1:
            raise ValueError(f"{router}: unclosed frontmatter")
        desc = ""
        for line in text[4:end].splitlines():
            if line.startswith("description:"):
                desc = line.split(":", 1)[1].strip().strip('"').strip("'")
                break
        if not desc:
            raise ValueError(f"{router}: missing description")
        descriptions[router] = desc
    return descriptions


def check_cases(cases_path: Path, skills_dir: Path = SKILLS_DIR) -> dict:
    data = json.loads(cases_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("cases"), list) or not data["cases"]:
        raise ValueError("Expected a nonempty cases array.")
    descriptions = load_router_descriptions(skills_dir)
    failures: list[dict] = []
    positive = 0
    negative = 0

    for case in data["cases"]:
        cid = case.get("id", "<unnamed>")
        router = case.get("expected_router")
        module = case.get("expected_module")
        if router is None:
            negative += 1
            prompt_lower = str(case.get("prompt", "")).lower()
            collided = [t for t in EXPLICIT_TOOLS if t in prompt_lower]
            if collided:
                failures.append({"id": cid, "reason": f"negative case mentions explicit tool(s): {collided}"})
            continue
        positive += 1
        if router not in descriptions:
            failures.append({"id": cid, "reason": f"unknown router: {router}"})
            continue
        if module and not (skills_dir / router / module / "SKILL.md").is_file():
            failures.append({"id": cid, "reason": f"missing module {router}/{module}/SKILL.md"})
        desc_lower = descriptions[router].lower()
        missing = [term for term in case.get("required_terms", []) if term.lower() not in desc_lower]
        if missing:
            failures.append({"id": cid, "reason": f"{router} description missing terms: {missing}"})

    return {
        "kind": "description-coverage",
        "positive": positive,
        "negative": negative,
        "total": positive + negative,
        "failures": failures,
        "status": "pass" if not failures else "fail",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "cases",
        nargs="?",
        default=str(Path(__file__).with_name("cases.json")),
        help="Path to trigger cases JSON file",
    )
    args = parser.parse_args()
    try:
        report = check_cases(Path(args.cases))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
