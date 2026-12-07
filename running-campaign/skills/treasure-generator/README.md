# Treasure Generator skill

A GitHub Copilot Agent Skill with a dependency-free, seeded Python CLI that
rolls loot from user-supplied weighted JSON tables. Entries can grant coins
using dice expressions such as `2d6x10 gp` and can roll on other tables, with
cycle detection and a depth limit. The same seed, options, and input always
produce identical output (a bundled SplitMix64 generator avoids depending on
Python's `random` module). No published treasure tables, hoard rules, or magic
items are bundled; `rules_version` (`"2014"` or `"2024"`) is required and
recorded but never used to load tables. Unknown keys are reported as
unsupported.

## Files

- `SKILL.md` — skill definition Copilot loads when a request matches.
- `treasure_generator.py` — Python 3.9+ standard-library CLI.
- `tables.example.json` — an original, fictional swamp smugglers' cache table
  set (no published setting, items, or tables).
- `output.example.json` — generated with `--seed 4207 --table smugglers-cache --rolls 3`.
- `tests/test_treasure_generator.py` — dice parsing, determinism, weighting,
  references, cycles, depth, validation, and example-output tests.
- `tests/README.md` — how to run those tests.

## Install

Copy this directory to `.github/skills/treasure-generator/` in your campaign
repository, then replace the example tables with your own.

## Run locally

From the library root (Python 3.9 or newer, no packages needed):

```sh
python3 running-campaign/skills/treasure-generator/treasure_generator.py \
  running-campaign/skills/treasure-generator/tables.example.json \
  --seed 4207 --table smugglers-cache --rolls 3
python3 -m unittest discover -s running-campaign/skills/treasure-generator/tests -p 'test_*.py' -v
```

Regenerate the sample report by adding
`--output running-campaign/skills/treasure-generator/output.example.json`.

## Limits

Coin expressions support `NdM` (1-100 dice, 1-1000 sides) with an optional
`xK` multiplier and a unit label; no `+` modifiers. Totals are summed per exact
unit label without exchange rates. Weights must be positive integers. Any
`roll_on` cycle in the file is rejected, and nesting from the start table may
not exceed `--max-depth` (default 8). At most 1000 rolls per run.
