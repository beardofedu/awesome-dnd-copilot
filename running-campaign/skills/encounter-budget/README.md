# Encounter Budget skill

A GitHub Copilot Agent Skill with a dependency-free, deterministic Python CLI
that computes a party's XP budget for each user-defined difficulty label and
enumerates combinations of user-supplied creatures that fit each band. No
published XP thresholds, CR-to-XP tables, or creature statistics are bundled:
budgets, creature XP, and optional 2014-style count multipliers all come from
your input. `rules_version` (`"2014"` or `"2024"`) is required and recorded but
never used to load tables. Missing values are errors, unknown keys are reported
as unsupported, and the report never declares an encounter fair or safe.

## Files

- `SKILL.md` — skill definition Copilot loads when a request matches.
- `encounter_budget.py` — Python 3.9+ standard-library CLI.
- `input.example.json` / `output.example.json` — fictional sample party,
  placeholder budget numbers, invented creatures, and the generated report.
  The budget numbers are illustrative only, not published values.
- `tests/test_encounter_budget.py` — validation, budget math, enumeration
  bounds, multiplier, and example-output tests.
- `tests/README.md` — how to run those tests.

## Install

Copy this directory to `.github/skills/encounter-budget/` in your campaign
repository, then replace the example input with your own budget table and
roster.

## Run locally

From the library root (Python 3.9 or newer, no packages needed):

```sh
python3 running-campaign/skills/encounter-budget/encounter_budget.py \
  running-campaign/skills/encounter-budget/input.example.json
python3 -m unittest discover -s running-campaign/skills/encounter-budget/tests -p 'test_*.py' -v
```

Regenerate the sample report with
`--output running-campaign/skills/encounter-budget/output.example.json`.

## Limits

Arithmetic only: creature abilities, action economy, terrain, and party
resources are not modeled. Combinations are placed in the lowest band whose
budget they do not exceed, so budgets must strictly increase in
`difficulty_order`. Optional multipliers must cover creature counts 1 to
`max_creatures` exactly once. The search is capped at 250,000 combinations.
