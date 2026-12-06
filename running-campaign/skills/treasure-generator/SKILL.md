---
name: treasure-generator
description: Rolls seeded, reproducible loot from user-supplied weighted JSON treasure tables with coin dice and nested table references; use when a DM asks to roll or re-roll treasure from their own tables.
---

# Treasure Generator

Runs a dependency-free Python CLI that rolls on the user's own weighted loot
tables. Entries can add coins with dice expressions such as `2d6x10 gp` and can
roll on other tables. The same seed, options, and tables always give identical
output, so a result can be reproduced or audited later. No published treasure
tables, magic items, or hoard rules are bundled.

## When to use

- The DM wants to roll treasure from tables they wrote or are licensed to use.
- The DM wants a reproducible result (same seed, same loot) for prep notes.
- Do not use it to recall official treasure tables; ask the user for their
  tables instead of inventing published content.

## Inputs

A JSON file shaped like [tables.example.json](./tables.example.json):

- `rules_version`: `"2014"` or `"2024"`; recorded only, never used to load tables.
- `tables`: `{ name: { "entries": [ ... ] } }`. Each entry needs an integer
  `weight` of at least 1 and non-empty `text`; optional `coins` (array of
  `NdM unit` or `NdMxK unit` strings) and optional `roll_on` (array of table
  names, repeats allowed).

Options: `--seed` (required integer), `--table` (required start table),
`--rolls` (1-1000, default 1), `--max-depth` (roll_on nesting limit, default 8),
`--output` (optional file). Unknown table references, any `roll_on` cycle, and
nesting deeper than `--max-depth` are errors. Unknown keys are listed in
`unsupported_input_fields` and ignored.

## Run

```sh
python3 .github/skills/treasure-generator/treasure_generator.py tables.json --seed 4207 --table smugglers-cache --rolls 3
```

If the user gives no seed, pick one, say which, and include it in your reply so
they can reproduce the roll. Exit code 2 means invalid input or options; show
the `error:` message.

## Interpret the output

See [output.example.json](./output.example.json).

- `seed`, `generator`, `start_table`, `rolls_requested`, `max_depth`: what produced the result.
- `rolls[].steps`: every table rolled, in order, with `path` (table chain from
  the start table), `depth`, `weight_roll` out of `total_weight`, chosen
  `entry_index` and `text`, and each coin roll's `dice`, `multiplier`, `amount`, `unit`.
- `rolls[].coin_totals` and top-level `coin_totals`: sums per exact unit label; no exchange rates.

Summarize the found items and totals for the DM; they are suggestions until the DM records them.

## Limits

- Coin dice support only `NdM` with an optional `xK` multiplier and a unit label (no `+` modifiers).
- Units are summed by exact label; `gp` and `GP` are different units.
- Uses only the supplied tables; do not add published items or hoard rules.
