import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))
import treasure_generator as treasure  # noqa: E402

EXAMPLE_ARGS = ["--seed", "4207", "--table", "smugglers-cache", "--rolls", "3"]


def tables(**extra):
    data = {
        "rules_version": "2014",
        "tables": {
            "root": {"entries": [{"weight": 1, "text": "Root find", "coins": ["2d6x10 gp"], "roll_on": ["leaf", "leaf"]}]},
            "leaf": {"entries": [{"weight": 1, "text": "Leaf A"}, {"weight": 3, "text": "Leaf B", "coins": ["1d4 sp"]}]},
        },
    }
    data.update(extra)
    return data


class TreasureGeneratorTests(unittest.TestCase):
    def assertInputError(self, fragment, data=None, **options):
        options = {"seed": 1, "table": "root", "rolls": 1, **options}
        with self.assertRaises(treasure.InputError) as caught:
            treasure.generate(tables() if data is None else data, **options)
        self.assertIn(fragment, str(caught.exception))

    def test_parse_coins_accepts_dice_multiplier_and_unit(self):
        self.assertEqual(treasure.parse_coins("2d6x10 gp"), (2, 6, 10, "gp"))
        self.assertEqual(treasure.parse_coins(" 3d4 sp "), (3, 4, 1, "sp"))
        self.assertEqual(treasure.parse_coins("1d8 x 5 moon marks"), (1, 8, 5, "moon marks"))

    def test_parse_coins_rejects_malformed_or_out_of_range(self):
        for expression in ("2d6", "d6 gp", "2d6x gp", "2d6+3 gp", "0d6 gp", "1d0 gp", "101d6 gp", "1d6x0 gp", 5):
            with self.subTest(expression=expression), self.assertRaises(treasure.InputError):
                treasure.parse_coins(expression)

    def test_same_seed_is_identical_and_different_seed_differs(self):
        first = treasure.generate(tables(), seed=99, table="root", rolls=20)
        second = treasure.generate(copy.deepcopy(tables()), seed=99, table="root", rolls=20)
        other = treasure.generate(tables(), seed=100, table="root", rolls=20)
        self.assertEqual(first, second)
        self.assertNotEqual(first["rolls"], other["rolls"])

    def test_prng_sequence_is_pinned(self):
        rng = treasure.SplitMix64(0)
        self.assertEqual(rng.next64(), 0xE220A8397B1DCDAF)

    def test_roll_on_follows_references_and_records_paths_and_totals(self):
        report = treasure.generate(tables(), seed=7, table="root", rolls=2)
        for roll in report["rolls"]:
            steps = roll["steps"]
            self.assertEqual([step["path"] for step in steps], [["root"], ["root", "leaf"], ["root", "leaf"]])
            self.assertEqual([step["depth"] for step in steps], [0, 1, 1])
            gp = steps[0]["coins"][0]
            self.assertEqual(gp["amount"], sum(gp["dice"]) * 10)
            self.assertTrue(all(1 <= die <= 6 for die in gp["dice"]))
            sp = sum(coin["amount"] for step in steps for coin in step["coins"] if coin["unit"] == "sp")
            self.assertEqual(roll["coin_totals"].get("sp", 0), sp)
        for unit in ("gp", "sp"):
            self.assertEqual(
                report["coin_totals"].get(unit, 0),
                sum(roll["coin_totals"].get(unit, 0) for roll in report["rolls"]),
            )

    def test_weighted_selection_uses_cumulative_weights(self):
        report = treasure.generate(tables(), seed=3, table="leaf", rolls=200)
        for roll in report["rolls"]:
            step = roll["steps"][0]
            self.assertEqual(step["total_weight"], 4)
            self.assertEqual(step["entry_index"], 0 if step["weight_roll"] == 1 else 1)

    def test_cycles_and_unknown_references_are_rejected(self):
        data = tables()
        data["tables"]["leaf"]["entries"][0]["roll_on"] = ["root"]
        self.assertInputError("cycle detected: leaf -> root -> leaf", data)
        data = tables()
        data["tables"]["leaf"]["entries"][0]["roll_on"] = ["leaf"]
        self.assertInputError("cycle detected: leaf -> leaf", data)
        data = tables()
        data["tables"]["leaf"]["entries"][0]["roll_on"] = ["missing"]
        self.assertInputError("unknown table 'missing'", data)

    def test_depth_limit_is_enforced(self):
        self.assertInputError("depth 1, above --max-depth 0", max_depth=0)
        self.assertEqual(treasure.generate(tables(), seed=1, table="leaf", rolls=1, max_depth=0)["max_depth"], 0)

    def test_validation_rejects_missing_or_invalid_values(self):
        cases = [
            (lambda d: d.pop("rules_version"), "rules_version"),
            (lambda d: d["tables"]["leaf"]["entries"][0].update(weight=0), "weight"),
            (lambda d: d["tables"]["leaf"]["entries"][0].update(weight=True), "weight"),
            (lambda d: d["tables"]["leaf"]["entries"][0].pop("text"), "text"),
            (lambda d: d["tables"]["leaf"].update(entries=[]), "entries"),
            (lambda d: d["tables"]["root"]["entries"][0].update(coins="2d6 gp"), "coins"),
        ]
        for mutate, fragment in cases:
            with self.subTest(fragment=fragment):
                data = tables()
                mutate(data)
                self.assertInputError(fragment, data)
        self.assertInputError("--table: unknown table", table="nope")
        self.assertInputError("--rolls", rolls=0)
        self.assertInputError("--seed", seed=-1)

    def test_unsupported_keys_are_reported_not_applied(self):
        data = tables(hoard_tier=3)
        data["tables"]["leaf"]["entries"][0]["magic_item"] = "x"
        report = treasure.generate(data, seed=5, table="root", rolls=1)
        self.assertEqual(report["unsupported_input_fields"], ["$.hoard_tier", "$.tables.leaf.entries[0].magic_item"])
        self.assertEqual(report["rolls"], treasure.generate(tables(), seed=5, table="root", rolls=1)["rolls"])

    def test_example_output_matches_script(self):
        completed = subprocess.run(
            [sys.executable, str(SKILL / "treasure_generator.py"), str(SKILL / "tables.example.json"), *EXAMPLE_ARGS],
            check=True, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(completed.stdout, (SKILL / "output.example.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(completed.stdout)["seed"], 4207)

    def test_cli_requires_seed_and_reports_errors(self):
        missing_seed = subprocess.run(
            [sys.executable, str(SKILL / "treasure_generator.py"), str(SKILL / "tables.example.json"), "--table", "oddments"],
            capture_output=True, text=True,
        )
        self.assertEqual(missing_seed.returncode, 2)
        self.assertIn("--seed", missing_seed.stderr)


if __name__ == "__main__":
    unittest.main()
