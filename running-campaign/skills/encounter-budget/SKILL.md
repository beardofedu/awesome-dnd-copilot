---
name: encounter-budget
description: Computes a party's XP budget per difficulty from a user-supplied budget table and lists creature combinations from a user-supplied roster that fit each band; use when a DM asks what mix of their own creatures fits an encounter budget.
---

# Encounter Budget

Runs a dependency-free Python CLI that sums a party's XP budget for each
user-defined difficulty label, then deterministically enumerates combinations
of the user's candidate creatures whose total XP falls in each band. Every
budget, XP value, and optional count multiplier comes from the user's input; no
published tables are bundled. The report is arithmetic only and never declares
an encounter fair, safe, or balanced.

## When to use

- The DM wants encounter options that fit their party's XP budget.
- The DM has their own budget table and creature XP values (from books they
  own or homebrew) and wants the combinations worked out.
- Do not use it to look up official XP thresholds or creature XP; ask the user
  to supply those numbers instead of inventing them.

## Inputs

A JSON file shaped like [input.example.json](./input.example.json):

- `rules_version`: `"2014"` or `"2024"`; recorded only, never used to load tables.
- `party`: `[{ "id", "level" }]` with unique IDs and integer levels.
- `difficulty_order`: labels from lowest to highest budget, e.g. `["light", "steady", "stiff"]`.
- `budget_table`: `{ label: { "level": per-character XP } }` covering every party level; labels must match `difficulty_order`.
- `roster`: `[{ "id", "name", "xp", "max_count"? }]`.
- `limits`: `{ "max_creatures", "max_results_per_band" }`; both required.
- `multipliers` (optional, for 2014-style adjustments): `[{ "min_count", "max_count" (or null), "multiplier" }]` covering counts 1..`max_creatures` exactly once. Applied only when supplied.

Missing values are errors, not defaults. Unknown keys are listed in
`unsupported_input_fields` and ignored.

## Run

```sh
python3 .github/skills/encounter-budget/encounter_budget.py input.json
python3 .github/skills/encounter-budget/encounter_budget.py input.json --output report.json
```

Exit code 2 means invalid input; show the `error:` message to the user and ask
for the missing or corrected value.

## Interpret the output

See [output.example.json](./output.example.json).

- `party_budget`: per-character and total budget for each label.
- `difficulty_bands`: each band holds combinations with compared XP above the
  previous label's total and at most this label's total. Combinations are
  sorted by compared XP (highest first), then fewer creatures, then IDs.
  `total_matches`, `shown`, and `truncated` show how many were cut by
  `max_results_per_band`.
- `compared_xp` equals `raw_xp`, or `raw_xp × multiplier` when multipliers were supplied.
- `inputs_used` echoes the party, labels, roster IDs, limits, and multipliers used.

Present options as XP arithmetic. Do not call any result safe, fair, deadly, or balanced.

## Limits

- Ignores creature abilities, action economy, terrain, and party resources.
- The search is capped at 250,000 combinations; lower `max_creatures` or add `max_count` if the tool reports the limit.
- Only uses numbers the user supplies; do not fill gaps with remembered rules values.
