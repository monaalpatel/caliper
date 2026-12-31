#!/usr/bin/env python3
"""Report confidence and index coverage for source-backed deployment paths."""

import argparse
import json
from pathlib import Path
import re
import sys


CONFIDENCE = ("unknown", "inferred", "configured", "observed")
LOCATION = re.compile(r"[^\n]+:[1-9][0-9]*")


def required_text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected nonempty {key}.")
    return value


def evidence_paths(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    revision = required_text(data, "revision")
    index = data.get("index")
    if index is not None and not isinstance(index, dict):
        raise ValueError("index must be an object or null.")
    index_revision = required_text(index, "revision") if index is not None else None
    excluded = index.get("excluded", []) if index is not None else []
    if not isinstance(excluded, list) or any(not isinstance(path, str) or not path.strip() for path in excluded):
        raise ValueError("index.excluded must list paths.")
    environments = data.get("environments")
    if not isinstance(environments, dict) or not environments:
        raise ValueError("Provide at least one environment.")
    paths = {}
    for environment, hops in environments.items():
        if not environment.strip() or not isinstance(hops, list) or not hops:
            raise ValueError("Each named environment needs at least one hop.")
        previous = None
        for hop in hops:
            if not isinstance(hop, dict):
                raise ValueError(f"{environment}: each hop must be an object.")
            origin = required_text(hop, "from")
            target = required_text(hop, "to")
            confidence = required_text(hop, "confidence")
            if previous is not None and previous != origin:
                raise ValueError(f"{environment}: disconnected hop from {origin}, expected {previous}.")
            if confidence not in CONFIDENCE:
                raise ValueError(f"{environment}: invalid confidence {confidence}.")
            sources = hop.get("sources", [])
            if not isinstance(sources, list) or any(
                not isinstance(source, str) or not LOCATION.fullmatch(source) for source in sources
            ):
                raise ValueError(f"{environment}: sources must cite file:line.")
            if confidence in ("configured", "observed") and not sources:
                raise ValueError(f"{environment}: support {confidence} hops with a source location.")
            if confidence != "configured":
                required_text(hop, "observation" if confidence == "observed" else "reason")
            previous = target
        rank = min(CONFIDENCE.index(hop["confidence"]) for hop in hops)
        paths[environment] = {
            "confidence": CONFIDENCE[rank],
            "hops": hops,
            "weakest_hops": [i for i, hop in enumerate(hops, 1) if hop["confidence"] == CONFIDENCE[rank]],
        }
    return {
        "revision": revision,
        "index": {"revision": index_revision, "stale": index_revision != revision if index_revision else None,
                  "excluded": excluded},
        "environments": paths,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="JSON trace file or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        report = evidence_paths(json.loads(raw))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
    return 1 if any(row["confidence"] in ("unknown", "inferred")
                    for row in report["environments"].values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
