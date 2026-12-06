#!/usr/bin/env python3
"""Seeded, deterministic loot rolls over user-supplied weighted JSON tables.

No published treasure tables are bundled. Every entry, weight, and coin
expression comes from the input file. The same seed, options, and input always
produce identical output on any Python 3.9+ interpreter because the generator
uses its own SplitMix64 implementation instead of the `random` module.
"""

import argparse
import json
import re
import sys
from pathlib import Path

RULES_VERSIONS = {"2014", "2024"}
GENERATOR = "splitmix64-v1"
MASK64 = (1 << 64) - 1
DEFAULT_MAX_DEPTH = 8
MAX_ROLLS = 1000
MAX_DICE = 100
MAX_SIDES = 1000
MAX_MULTIPLIER = 1_000_000
COIN_PATTERN = re.compile(r"([0-9]+)d([0-9]+)(?:\s*x\s*([0-9]+))?\s+([A-Za-z][A-Za-z0-9_-]*(?: [A-Za-z0-9_-]+)*)")

TOP_LEVEL_KEYS = {"rules_version", "tables"}
TABLE_KEYS = {"entries"}
ENTRY_KEYS = {"weight", "text", "coins", "roll_on"}


class InputError(ValueError):
    """Raised when input or options are incomplete or invalid."""


class SplitMix64:
    """Small portable PRNG so results never depend on the `random` module version."""

    def __init__(self, seed):
        self.state = seed & MASK64

    def next64(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        value = self.state
        value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
        return value ^ (value >> 31)

    def below(self, bound):
        # Rejection sampling avoids modulo bias.
        limit = ((1 << 64) // bound) * bound
        while True:
            value = self.next64()
            if value < limit:
                return value % bound


def parse_coins(expression, path="coins"):
    """Parse 'NdM[xK] unit' into (count, sides, multiplier, unit)."""
    if not isinstance(expression, str):
        raise InputError(f"{path}: expected a string such as '2d6x10 gp'")
    match = COIN_PATTERN.fullmatch(expression.strip())
    if not match:
        raise InputError(f"{path}: {expression!r} must look like 'NdM unit' or 'NdMxK unit' (for example '2d6x10 gp')")
    count, sides = int(match.group(1)), int(match.group(2))
    multiplier = int(match.group(3)) if match.group(3) is not None else 1
    if not 1 <= count <= MAX_DICE:
        raise InputError(f"{path}: dice count must be between 1 and {MAX_DICE}")
    if not 1 <= sides <= MAX_SIDES:
        raise InputError(f"{path}: die sides must be between 1 and {MAX_SIDES}")
    if not 1 <= multiplier <= MAX_MULTIPLIER:
        raise InputError(f"{path}: multiplier must be between 1 and {MAX_MULTIPLIER}")
    return count, sides, multiplier, match.group(4)


def _validate(data):
    if not isinstance(data, dict):
        raise InputError("$: expected a JSON object")
    unsupported = [f"$.{key}" for key in sorted(set(data) - TOP_LEVEL_KEYS)]
    rules_version = data.get("rules_version")
    if not isinstance(rules_version, str) or rules_version not in RULES_VERSIONS:
        raise InputError("$.rules_version: explicitly choose '2014' or '2024'")
    raw_tables = data.get("tables")
    if not isinstance(raw_tables, dict) or not raw_tables:
        raise InputError("$.tables: required non-empty object of named tables")

    tables = {}
    for name, table in raw_tables.items():
        path = f"$.tables.{name}"
        if not name.strip() or name != name.strip():
            raise InputError(f"{path}: table names must be non-empty without leading/trailing whitespace")
        if not isinstance(table, dict):
            raise InputError(f"{path}: expected an object with 'entries'")
        entries = table.get("entries")
        if not isinstance(entries, list) or not entries:
            raise InputError(f"{path}.entries: required non-empty array")
        unsupported.extend(f"{path}.{key}" for key in sorted(set(table) - TABLE_KEYS))
        parsed = []
        for index, entry in enumerate(entries):
            entry_path = f"{path}.entries[{index}]"
            if not isinstance(entry, dict):
                raise InputError(f"{entry_path}: expected an object")
            weight = entry.get("weight")
            if isinstance(weight, bool) or not isinstance(weight, int) or weight < 1:
                raise InputError(f"{entry_path}.weight: required integer of at least 1")
            text = entry.get("text")
            if not isinstance(text, str) or not text.strip():
                raise InputError(f"{entry_path}.text: required non-empty string")
            coins = entry.get("coins", [])
            if not isinstance(coins, list):
                raise InputError(f"{entry_path}.coins: expected an array of strings")
            parsed_coins = [
                (expression.strip(), parse_coins(expression, f"{entry_path}.coins[{i}]"))
                for i, expression in enumerate(coins)
            ]
            roll_on = entry.get("roll_on", [])
            if not isinstance(roll_on, list) or not all(isinstance(ref, str) for ref in roll_on):
                raise InputError(f"{entry_path}.roll_on: expected an array of table names")
            for i, ref in enumerate(roll_on):
                if ref not in raw_tables:
                    raise InputError(f"{entry_path}.roll_on[{i}]: unknown table {ref!r}")
            unsupported.extend(f"{entry_path}.{key}" for key in sorted(set(entry) - ENTRY_KEYS))
            parsed.append({"weight": weight, "text": text, "coins": parsed_coins, "roll_on": list(roll_on)})
        tables[name] = parsed
    _reject_cycles(tables)
    return rules_version, tables, unsupported


def _references(tables, name):
    return sorted({ref for entry in tables[name] for ref in entry["roll_on"]})


def _reject_cycles(tables):
    state = {}

    def visit(name, trail):
        state[name] = "active"
        for ref in _references(tables, name):
            if state.get(ref) == "active":
                cycle = trail[trail.index(ref):] + [ref]
                raise InputError(f"$.tables: roll_on cycle detected: {' -> '.join(cycle)}")
            if ref not in state:
                visit(ref, trail + [ref])
        state[name] = "done"

    for name in sorted(tables):
        if name not in state:
            visit(name, [name])


def _depth(tables, name):
    refs = _references(tables, name)
    return 0 if not refs else 1 + max(_depth(tables, ref) for ref in refs)


def generate(data, *, seed, table, rolls, max_depth=DEFAULT_MAX_DEPTH):
    """Return a JSON-serializable loot report. Same arguments always give the same report."""
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= MASK64:
        raise InputError(f"--seed: required integer between 0 and {MASK64}")
    if isinstance(rolls, bool) or not isinstance(rolls, int) or not 1 <= rolls <= MAX_ROLLS:
        raise InputError(f"--rolls: must be an integer between 1 and {MAX_ROLLS}")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 0:
        raise InputError("--max-depth: must be a non-negative integer")
    rules_version, tables, unsupported = _validate(data)
    if table not in tables:
        raise InputError(f"--table: unknown table {table!r}; available: {', '.join(sorted(tables))}")
    nesting = _depth(tables, table)
    if nesting > max_depth:
        raise InputError(f"--table {table!r}: roll_on nesting reaches depth {nesting}, above --max-depth {max_depth}")

    rng = SplitMix64(seed)
    grand_totals = {}

    def roll_table(name, parents, steps, totals):
        entries = tables[name]
        total_weight = sum(entry["weight"] for entry in entries)
        weight_roll = rng.below(total_weight) + 1
        running = 0
        for index, entry in enumerate(entries):
            running += entry["weight"]
            if weight_roll <= running:
                break
        coins = []
        for expression, (count, sides, multiplier, unit) in entry["coins"]:
            dice = [rng.below(sides) + 1 for _ in range(count)]
            amount = sum(dice) * multiplier
            totals[unit] = totals.get(unit, 0) + amount
            coins.append({"expression": expression, "dice": dice, "multiplier": multiplier, "amount": amount, "unit": unit})
        path = parents + [name]
        steps.append({
            "path": path,
            "depth": len(parents),
            "table": name,
            "entry_index": index,
            "weight_roll": weight_roll,
            "total_weight": total_weight,
            "text": entry["text"],
            "coins": coins,
        })
        for ref in entry["roll_on"]:
            roll_table(ref, path, steps, totals)

    results = []
    for number in range(1, rolls + 1):
        steps, totals = [], {}
        roll_table(table, [], steps, totals)
        for unit, amount in totals.items():
            grand_totals[unit] = grand_totals.get(unit, 0) + amount
        results.append({"roll": number, "steps": steps, "coin_totals": dict(sorted(totals.items()))})

    return {
        "rules_version": rules_version,
        "seed": seed,
        "generator": GENERATOR,
        "start_table": table,
        "rolls_requested": rolls,
        "max_depth": max_depth,
        "rolls": results,
        "coin_totals": dict(sorted(grand_totals.items())),
        "unsupported_input_fields": unsupported,
        "notes": [
            "All entries, weights, and coin expressions come from the supplied tables; no published treasure tables are bundled.",
            "rules_version is recorded for context only and is not used to load tables.",
            "weight_roll is 1..total_weight; the first entry whose cumulative weight reaches it is chosen.",
            "Coin totals are summed per exact unit label; no exchange rates are applied.",
            "Results are suggestions for the DM; they do not change campaign canon until the DM records them.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, help="path to user-supplied JSON tables")
    parser.add_argument("--seed", type=int, required=True, help="integer seed (0 to 2**64-1); reuse it to reproduce results")
    parser.add_argument("--table", required=True, help="name of the table to start rolling on")
    parser.add_argument("--rolls", type=int, default=1, help=f"number of rolls on the start table (1-{MAX_ROLLS}, default 1)")
    parser.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH,
                        help=f"maximum roll_on nesting depth (default {DEFAULT_MAX_DEPTH})")
    parser.add_argument("-o", "--output", type=Path, help="write JSON here instead of stdout")
    args = parser.parse_args(argv)
    try:
        with args.input.open(encoding="utf-8") as source:
            data = json.load(source)
        result = generate(data, seed=args.seed, table=args.table, rolls=args.rolls, max_depth=args.max_depth)
        rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, json.JSONDecodeError, InputError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    main()
