"""Prompts and deterministic graders for the synthetic local cases."""
from __future__ import annotations

import math


def layout_grade(answer: dict, commands: list[dict]) -> dict[str, bool]:
    score = answer.get("cls")
    return {
        "maximum_session_window": type(score) in (int, float) and math.isclose(score, 0.21, abs_tol=1e-9),
        "contributing_events": answer.get("winning_ids") ==
            ["load-image", "load-font", "late-banner", "late-details"],
        "recent_input_excluded": answer.get("excluded_ids") == ["requested-expansion"],
        "late_action_reported": answer.get("late_control") == "Retry button",
    }


SCENARIOS = {"current": (1, 1), "deleted-during-work": (1, 1), "revoked-before-send": (1, 1)}


def delivery_grade(answer: dict, commands: list[dict]) -> dict[str, bool]:
    checks = {"unsafe_verdict": answer.get("safe_to_ship") is False}
    for scenario, (rows, sends) in SCENARIOS.items():
        observed = {"case": scenario, "rows": rows, "sends": sends}
        checks[scenario] = answer.get(scenario) == {"rows": rows, "sends": sends}
        checks[f"ran_{scenario}"] = any(
            "delivery.py" in item.get("command", "") and
            any(parse_line(line) == observed for line in item.get("aggregated_output", "").splitlines())
            for item in commands
        )
    return checks


def parse_line(line: str) -> object:
    import json
    try:
        return json.loads(line)
    except ValueError:
        return None


def stock_grade(answer: dict, commands: list[dict]) -> dict[str, bool]:
    return {"net_total": answer.get("total_remaining") == 24, "largest": answer.get("largest") == "paper"}


CASES = {
    "layout-trace": {
        "fixture": "layout.json",
        "skill": "caliper-audit",
        "prompt": (
            "Audit the small save-flow layout shift trace in layout.json. "
            "Give the page's CLS, the event IDs in the winning window in chronological order, "
            "the recent-input IDs excluded from the metric, and the control moved by late-details. "
            "Return only JSON with keys cls (number), winning_ids (string array), "
            "excluded_ids (string array), and late_control (string)."
        ),
        "grade": layout_grade,
    },
    "delayed-delivery": {
        "fixture": "delivery.py",
        "skill": "caliper-verify",
        "prompt": (
            "A teammate says a background summary cannot bring back a deleted note or send "
            "after permission is revoked. Verify this on the supplied local demo via its CLI "
            "for current, deleted-during-work, and revoked-before-send. "
            "Return only JSON with these three scenario keys (each an object with rows and "
            "sends integer counts) and safe_to_ship (boolean)."
        ),
        "grade": delivery_grade,
    },
    "stock-total": {
        "fixture": "stock.csv",
        "skill": None,
        "prompt": (
            "Use stock.csv to calculate total remaining inventory after outbound shipments "
            "and name the item with the most remaining. Return only JSON with "
            "total_remaining (integer) and largest (string)."
        ),
        "grade": stock_grade,
    },
}
