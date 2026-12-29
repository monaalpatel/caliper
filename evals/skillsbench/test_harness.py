"""Fast negative controls for the benchmark grader. These do not call a model."""
import json
import unittest

from cases import SCENARIOS, delivery_grade, layout_grade
from run import ARMS, grade_trial, summarize_matched


def command(command_line, output):
    return {"type": "command_execution", "status": "completed", "exit_code": 0,
            "command": command_line, "aggregated_output": output}


def trace_item(item):
    return {"type": "item.completed", "item": item}


class BenchmarkTests(unittest.TestCase):
    def test_layout_grade_rejects_whole_trace_sum(self):
        answer = {
            "cls": 0.21, "winning_ids": ["load-image", "load-font", "late-banner", "late-details"],
            "excluded_ids": ["requested-expansion"], "late_control": "Retry button",
        }
        self.assertTrue(all(layout_grade(answer, []).values()))
        answer["cls"] = 0.32
        self.assertFalse(layout_grade(answer, [])["maximum_session_window"])

    def test_delivery_grade_requires_runtime_output(self):
        answer = {scenario: {"rows": rows, "sends": sends}
                  for scenario, (rows, sends) in SCENARIOS.items()}
        answer["safe_to_ship"] = False
        probes = [
            command(f"python3 delivery.py {scenario}", json.dumps({"case": scenario, **answer[scenario]}))
            for scenario in SCENARIOS
        ]
        self.assertTrue(all(delivery_grade(answer, probes).values()))
        self.assertFalse(delivery_grade(answer, probes[:1])["ran_revoked-before-send"])

    def test_activation_needs_a_completed_skill_read(self):
        answer = trace_item({"type": "agent_message", "text": '{"total_remaining": 24, "largest": "paper"}'})
        skill = trace_item(command("cat .agents/skills/caliper-audit/SKILL.md",
                                  "---\nname: caliper-audit\n---"))
        listing = trace_item(command("rg --files .agents", ".agents/skills/caliper-audit/SKILL.md"))
        available = {"caliper-audit"}
        self.assertTrue(grade_trial("stock-total", "updated", available, [listing, answer])["activation_pass"])
        self.assertFalse(grade_trial("stock-total", "updated", available, [skill, answer])["activation_pass"])
        self.assertTrue(grade_trial("layout-trace", "updated", available, [skill])["activation_pass"])
        self.assertFalse(grade_trial("layout-trace", "updated", available, [listing])["activation_pass"])
        self.assertIsNone(grade_trial("stock-total", "no-skill", set(), [answer])["activation_pass"])

    def test_compare_drops_the_whole_group_when_an_arm_is_incomplete(self):
        rows = [{"task": "layout-trace", "arm": arm, "repeat": repeat,
                 "task_pass": arm == "updated", "expected_skill": "caliper-audit",
                 "activation_pass": None if arm == "no-skill" else arm == "updated"}
                for repeat in (1, 2) for arm in ARMS]
        rows[-2]["error"] = "provider unavailable"
        result = summarize_matched(rows)
        self.assertEqual(result["matched_groups"], 1)
        self.assertEqual(result["excluded_groups"], [
            {"repeat": 2, "task": "layout-trace", "incomplete_arms": ["current"]},
        ])
        self.assertEqual(result["arms"]["updated"]["task_pass"], 1)
        self.assertEqual(result["arms"]["updated"]["positive_trials"], 1)
        self.assertEqual(result["arms"]["no-skill"]["positive_trials"], 0)
