#!/usr/bin/env python3
"""Compare named, observed UI interaction results from the same test scope."""

import argparse
import json
from pathlib import Path
import sys


def snapshot(data):
    if not isinstance(data, dict) or not isinstance(data.get("scope"), str) or not data["scope"].strip():
        raise ValueError("Each snapshot needs a nonempty scope.")
    checks = data.get("checks")
    if not isinstance(checks, dict) or not checks:
        raise ValueError("Each snapshot needs a nonempty checks object.")
    for name, check in checks.items():
        if not name.strip() or not isinstance(check, dict):
            raise ValueError("Each check needs a name and an object.")
        if set(check) not in ({"observed"}, {"gap"}):
            raise ValueError(f"{name}: supply either observed or gap.")
        if "gap" in check and (not isinstance(check["gap"], str) or not check["gap"].strip()):
            raise ValueError(f"{name}: give the reason the check was skipped.")
    return data["scope"], checks


def compare(before, after):
    before_scope, baseline = snapshot(before)
    after_scope, candidate = snapshot(after)
    if before_scope != after_scope:
        raise ValueError("Compare snapshots from the same route, fixture and test conditions.")
    rows = []
    for name in sorted(baseline.keys() | candidate.keys()):
        old = baseline.get(name, {"gap": "missing from baseline"})
        new = candidate.get(name, {"gap": "missing from candidate"})
        if "gap" in old or "gap" in new:
            status = "unverified"
        elif json.dumps(old, sort_keys=True) == json.dumps(new, sort_keys=True):
            status = "preserved"
        else:
            status = "changed"
        rows.append({"check": name, "status": status, "before": old, "after": new})
    counts = {status: sum(row["status"] == status for row in rows)
              for status in ("changed", "unverified", "preserved")}
    status = "changed" if counts["changed"] else "incomplete" if counts["unverified"] else "preserved"
    return {"scope": before_scope, "status": status, "counts": counts, "checks": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-",
                        help="JSON with before and after snapshots, or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict) or set(data) != {"before", "after"}:
            raise ValueError("Input must contain before and after snapshots.")
        report = compare(data["before"], data["after"])
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
    return {"preserved": 0, "changed": 1, "incomplete": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
