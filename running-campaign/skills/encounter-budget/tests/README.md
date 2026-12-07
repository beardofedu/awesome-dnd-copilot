# Encounter Budget tests

[`test_encounter_budget.py`](test_encounter_budget.py) checks supplied-budget
math, creature combinations, limits, validation, and the fictional example.
It does not establish that an encounter is balanced.

## First steps

From the library root, run:

```bash
python3 -m unittest discover -s running-campaign/skills/encounter-budget/tests -p 'test_*.py' -v
```

For an installed skill, use its `.github/skills/encounter-budget/tests` path.
See the [skill guide](../README.md) for input requirements.
