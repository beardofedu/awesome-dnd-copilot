import copy
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))
import encounter_budget as budget  # noqa: E402


def small():
    return {
        "rules_version": "2014",
        "party": [{"id": "a", "level": 1}, {"id": "b", "level": 2}],
        "difficulty_order": ["low", "high"],
        "budget_table": {"low": {"1": 10, "2": 20}, "high": {"1": 30, "2": 40}},
        "roster": [
            {"id": "x", "name": "Fictional X", "xp": 10},
            {"id": "y", "name": "Fictional Y", "xp": 25},
        ],
        "limits": {"max_creatures": 3, "max_results_per_band": 50},
    }


def combos(report, label):
    band = next(item for item in report["difficulty_bands"] if item["label"] == label)
    return [{c["id"]: c["count"] for c in combo["creatures"]} for combo in band["combinations"]]


class EncounterBudgetTests(unittest.TestCase):
    def assertInputError(self, data, fragment):
        with self.assertRaises(budget.InputError) as caught:
            budget.analyze(data)
        self.assertIn(fragment, str(caught.exception))

    def test_party_budget_sums_supplied_per_level_values(self):
        report = budget.analyze(small())
        totals = {row["label"]: row["total"] for row in report["party_budget"]}
        self.assertEqual(totals, {"low": 30, "high": 70})

    def test_combinations_land_in_exclusive_bands_sorted_deterministically(self):
        report = budget.analyze(small())
        # low: <= 30; high: > 30 and <= 70
        self.assertEqual(combos(report, "low"), [{"x": 3}, {"y": 1}, {"x": 2}, {"x": 1}])
        self.assertEqual(combos(report, "high"), [{"x": 1, "y": 2}, {"y": 2}, {"x": 2, "y": 1}, {"x": 1, "y": 1}])
        # 3x y = 75 exceeds the highest band.
        self.assertEqual(report["combinations_above_highest_budget"], 1)
        self.assertEqual(report["combinations_examined"], 9)

    def test_max_creatures_max_count_and_result_limit_bound_output(self):
        data = small()
        data["roster"][1]["max_count"] = 1
        data["limits"] = {"max_creatures": 2, "max_results_per_band": 2}
        report = budget.analyze(data)
        for band in report["difficulty_bands"]:
            self.assertLessEqual(band["shown"], 2)
            for combo in band["combinations"]:
                self.assertLessEqual(combo["creature_count"], 2)
                self.assertTrue(all(c["count"] <= 1 for c in combo["creatures"] if c["id"] == "y"))
        low = report["difficulty_bands"][0]
        self.assertEqual((low["total_matches"], low["shown"], low["truncated"]), (3, 2, True))

    def test_multipliers_apply_only_when_supplied(self):
        plain = budget.analyze(small())
        self.assertFalse(plain["inputs_used"]["multipliers_applied"])
        self.assertIn({"x": 3}, combos(plain, "low"))

        data = small()
        data["multipliers"] = [
            {"min_count": 1, "max_count": 1, "multiplier": 1},
            {"min_count": 2, "max_count": None, "multiplier": 1.5},
        ]
        report = budget.analyze(data)
        self.assertTrue(report["inputs_used"]["multipliers_applied"])
        self.assertNotIn({"x": 3}, combos(report, "low"))  # 30 * 1.5 = 45
        three_x = next(
            combo for band in report["difficulty_bands"] for combo in band["combinations"]
            if [(c["id"], c["count"]) for c in combo["creatures"]] == [("x", 3)]
        )
        self.assertEqual((three_x["raw_xp"], three_x["multiplier"], three_x["compared_xp"]), (30, 1.5, 45))

    def test_multiplier_ranges_must_cover_each_count_once(self):
        data = small()
        data["multipliers"] = [{"min_count": 1, "max_count": 2, "multiplier": 1}]
        self.assertInputError(data, "count 3 is not covered")
        data["multipliers"].append({"min_count": 2, "max_count": None, "multiplier": 2})
        self.assertInputError(data, "count 2 is covered by more than one range")

    def test_validation_rejects_missing_or_invalid_values(self):
        cases = [
            (lambda d: d.pop("rules_version"), "rules_version"),
            (lambda d: d["party"][0].update(level=True), "$.party[0].level"),
            (lambda d: d["budget_table"]["low"].pop("2"), "level(s) [2]"),
            (lambda d: d["budget_table"]["low"].update({"02": 5}), "positive integer string"),
            (lambda d: d["roster"][0].pop("xp"), "$.roster[0].xp: required"),
            (lambda d: d["roster"][1].update(id="x"), "duplicate ID"),
            (lambda d: d["roster"][0].update(xp=-1), "at least 0"),
            (lambda d: d["limits"].pop("max_creatures"), "max_creatures: required"),
            (lambda d: d.update(difficulty_order=["low", "mid"]), "must exactly match"),
            (lambda d: d.update(difficulty_order=["high", "low"]), "must exceed"),
        ]
        for mutate, fragment in cases:
            with self.subTest(fragment=fragment):
                data = copy.deepcopy(small())
                mutate(data)
                self.assertInputError(data, fragment)

    def test_search_limit_is_enforced(self):
        data = small()
        data["roster"] = [{"id": f"c{i:02d}", "name": f"Creature {i}", "xp": 1} for i in range(40)]
        data["limits"]["max_creatures"] = 8
        self.assertInputError(data, "above the tool limit")

    def test_unsupported_keys_are_reported_not_applied(self):
        data = small()
        data["encounter_multiplier"] = 3
        data["roster"][0]["cr"] = "1/4"
        report = budget.analyze(data)
        self.assertEqual(report["unsupported_input_fields"], ["$.encounter_multiplier", "$.roster[0].cr"])
        baseline = budget.analyze(small())
        self.assertEqual(report["party_budget"], baseline["party_budget"])
        self.assertEqual(report["difficulty_bands"], baseline["difficulty_bands"])

    def test_output_is_deterministic_regardless_of_roster_order(self):
        data = small()
        reversed_data = copy.deepcopy(data)
        reversed_data["roster"].reverse()
        self.assertEqual(budget.analyze(data), budget.analyze(reversed_data))

    def test_example_output_matches_script(self):
        completed = subprocess.run(
            [sys.executable, str(SKILL / "encounter_budget.py"), str(SKILL / "input.example.json")],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(completed.stdout, (SKILL / "output.example.json").read_text(encoding="utf-8"))

    def test_cli_reports_errors_with_exit_code_2(self):
        completed = subprocess.run(
            [sys.executable, str(SKILL / "encounter_budget.py"), str(SKILL / "missing.json")],
            capture_output=True, text=True,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertIn("error:", completed.stderr)


if __name__ == "__main__":
    unittest.main()
