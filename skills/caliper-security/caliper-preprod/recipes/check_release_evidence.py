#!/usr/bin/env python3
"""Evaluate recorded Ship Gate evidence for one explicitly selected release."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

CHECKS = ("SCAN", "SEC", "DB", "CODE", "DEP", "AI", "DEPLOY", "FE", "OBS")
REQUIRED_APPLICABLE = ("SCAN", "SEC", "CODE")
STATUSES = ("PASS", "BLOCKED", "INCOMPLETE", "NOT_APPLICABLE")
EXIT_CODES = {"PASS": 0, "BLOCKED": 1, "INCOMPLETE": 2}


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record: dict[str, object] = {}
    for name, value in pairs:
        if name in record:
            raise ValueError(f"Duplicate JSON key: {name}")
        record[name] = value
    return record


def has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evaluate(release: str, evidence: object) -> dict[str, object]:
    blockers: list[dict[str, str]] = []
    gaps: list[dict[str, str]] = []
    accepted: dict[str, dict[str, str]] = {}

    if not isinstance(evidence, dict):
        gaps.append({"check": "INPUT", "reason": "Expected a JSON object keyed by check."})
        evidence = {}
    for name in sorted(evidence.keys() - set(CHECKS)):
        gaps.append({"check": name, "reason": "Unknown check."})

    for name in CHECKS:
        record = evidence.get(name)
        if not isinstance(record, dict):
            gaps.append({"check": name, "reason": "Missing or invalid evidence record."})
            continue

        status = record.get("status")
        reference = record.get("evidence")
        if status == "BLOCKED":
            blockers.append({
                "check": name,
                "reason": reference if isinstance(reference, str) and reference.strip()
                else "Unresolved blocker reported without an evidence reference.",
            })

        if record.keys() != {"release", "status", "evidence"}:
            gaps.append({"check": name, "reason": "Expected release, status and evidence fields."})
        elif record["release"] != release:
            gaps.append({"check": name, "reason": "Evidence belongs to a different release."})
        elif status not in STATUSES:
            gaps.append({"check": name, "reason": "Unknown evidence status."})
        elif not has_text(reference):
            gaps.append({"check": name, "reason": "Missing evidence reference or justification."})
        elif status == "NOT_APPLICABLE" and name in REQUIRED_APPLICABLE:
            gaps.append({"check": name, "reason": "This check requires evidence."})
        elif status == "INCOMPLETE":
            gaps.append({"check": name, "reason": reference})
        else:
            accepted[name] = {"status": status, "evidence": reference}

    verdict = "BLOCKED" if blockers else "INCOMPLETE" if gaps else "PASS"
    return {"release": release, "verdict": verdict, "checks": accepted,
            "blockers": blockers, "gaps": gaps}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", required=True, help="Exact revision or artifact digest")
    parser.add_argument("evidence", type=Path, help="Reviewed evidence JSON")
    args = parser.parse_args()
    if not has_text(args.release) or args.release != args.release.strip():
        parser.error("--release must be a nonempty exact identity without surrounding whitespace")

    try:
        contents = args.evidence.read_text(encoding="utf-8")
        evidence = json.loads(contents, object_pairs_hook=unique_object)
    except (OSError, ValueError) as exc:
        report = {"release": args.release, "verdict": "INCOMPLETE", "checks": {},
                  "blockers": [], "gaps": [{"check": "INPUT", "reason": str(exc)}]}
    else:
        report = evaluate(args.release, evidence)

    print(json.dumps(report, indent=2))
    return EXIT_CODES[report["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
