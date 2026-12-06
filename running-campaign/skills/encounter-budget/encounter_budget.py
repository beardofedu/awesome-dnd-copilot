#!/usr/bin/env python3
"""Deterministic encounter XP-budget arithmetic over user-supplied tables and rosters.

No published rules tables are bundled: every budget, XP value, and optional
multiplier comes from the input file. The output never declares an encounter
fair, safe, or balanced.
"""

import argparse
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

RULES_VERSIONS = {"2014", "2024"}
ROUND_DIGITS = 4
# Tool safety bound on how many combinations may be examined; not a rules value.
SEARCH_LIMIT = 250_000
LEVEL_KEY = re.compile(r"[1-9][0-9]*")

TOP_LEVEL_KEYS = {"rules_version", "party", "budget_table", "difficulty_order", "roster", "limits", "multipliers"}
PARTY_KEYS = {"id", "level"}
ROSTER_KEYS = {"id", "name", "xp", "max_count"}
LIMIT_KEYS = {"max_creatures", "max_results_per_band"}
MULTIPLIER_KEYS = {"min_count", "max_count", "multiplier"}


class InputError(ValueError):
    """Raised when input is incomplete or invalid."""


def _exact(value, path, *, minimum=None, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{path}: expected a finite number (booleans are not numbers)")
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError(f"{path}: expected a finite number")
    number = Fraction(value) if isinstance(value, int) else Fraction(repr(value))
    if minimum is not None and number < minimum:
        raise InputError(f"{path}: must be at least {minimum}")
    if positive and number <= 0:
        raise InputError(f"{path}: must be greater than 0")
    return number


def _integer(value, path, *, minimum):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{path}: expected an integer")
    if value < minimum:
        raise InputError(f"{path}: must be at least {minimum}")
    return value


def _identifier(value, path):
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{path}: required non-empty string")
    if value != value.strip():
        raise InputError(f"{path}: leading/trailing whitespace is not allowed")
    return value


def _out(number):
    if number.denominator == 1:
        return int(number)
    return round(float(number), ROUND_DIGITS)


def _unsupported(entry, known, path, sink):
    sink.extend(f"{path}.{key}" for key in sorted(set(entry) - known))


def _validate(data):
    if not isinstance(data, dict):
        raise InputError("$: expected a JSON object")
    unsupported = [f"$.{key}" for key in sorted(set(data) - TOP_LEVEL_KEYS)]

    rules_version = data.get("rules_version")
    if not isinstance(rules_version, str) or rules_version not in RULES_VERSIONS:
        raise InputError("$.rules_version: explicitly choose '2014' or '2024'")

    party = data.get("party")
    if not isinstance(party, list) or not party:
        raise InputError("$.party: required non-empty array")
    members, seen = [], set()
    for index, entry in enumerate(party):
        path = f"$.party[{index}]"
        if not isinstance(entry, dict):
            raise InputError(f"{path}: expected an object")
        member_id = _identifier(entry.get("id"), f"{path}.id")
        if member_id in seen:
            raise InputError(f"{path}.id: duplicate ID {member_id!r}")
        seen.add(member_id)
        if "level" not in entry:
            raise InputError(f"{path}.level: required; missing values are not defaulted")
        members.append({"id": member_id, "level": _integer(entry["level"], f"{path}.level", minimum=1)})
        _unsupported(entry, PARTY_KEYS, path, unsupported)

    order = data.get("difficulty_order")
    if not isinstance(order, list) or not order:
        raise InputError("$.difficulty_order: required non-empty array of labels, lowest budget first")
    for index, label in enumerate(order):
        _identifier(label, f"$.difficulty_order[{index}]")
    if len(set(order)) != len(order):
        raise InputError("$.difficulty_order: labels must be unique")

    table = data.get("budget_table")
    if not isinstance(table, dict) or not table:
        raise InputError("$.budget_table: required object of {label: {level: xp}} supplied by you")
    if set(table) != set(order):
        raise InputError("$.budget_table: labels must exactly match $.difficulty_order")
    budgets = []
    needed_levels = sorted({member["level"] for member in members})
    for label in order:
        rows = table[label]
        path = f"$.budget_table.{label}"
        if not isinstance(rows, dict):
            raise InputError(f"{path}: expected an object keyed by level strings")
        parsed_rows = {}
        for key, value in rows.items():
            if not isinstance(key, str) or not LEVEL_KEY.fullmatch(key):
                raise InputError(f"{path}: level key {key!r} must be a positive integer string such as \"3\"")
            parsed_rows[int(key)] = _exact(value, f"{path}.{key}", minimum=0)
        missing = [level for level in needed_levels if level not in parsed_rows]
        if missing:
            raise InputError(f"{path}: no budget supplied for party level(s) {missing}; values are not defaulted")
        per_character = [
            {"id": member["id"], "level": member["level"], "xp": parsed_rows[member["level"]]}
            for member in members
        ]
        budgets.append({"label": label, "per_character": per_character, "total": sum(row["xp"] for row in per_character)})
    for previous, current in zip(budgets, budgets[1:]):
        if current["total"] <= previous["total"]:
            raise InputError(
                f"$.difficulty_order: party budget for {current['label']!r} must exceed {previous['label']!r} "
                "so bands do not overlap or invert"
            )

    limits = data.get("limits")
    if not isinstance(limits, dict):
        raise InputError("$.limits: required object with max_creatures and max_results_per_band")
    for key in LIMIT_KEYS:
        if key not in limits:
            raise InputError(f"$.limits.{key}: required; missing values are not defaulted")
    max_creatures = _integer(limits["max_creatures"], "$.limits.max_creatures", minimum=1)
    max_results = _integer(limits["max_results_per_band"], "$.limits.max_results_per_band", minimum=1)
    _unsupported(limits, LIMIT_KEYS, "$.limits", unsupported)

    roster = data.get("roster")
    if not isinstance(roster, list) or not roster:
        raise InputError("$.roster: required non-empty array")
    creatures, seen = [], set()
    for index, entry in enumerate(roster):
        path = f"$.roster[{index}]"
        if not isinstance(entry, dict):
            raise InputError(f"{path}: expected an object")
        creature_id = _identifier(entry.get("id"), f"{path}.id")
        if creature_id in seen:
            raise InputError(f"{path}.id: duplicate ID {creature_id!r}")
        seen.add(creature_id)
        name = _identifier(entry.get("name"), f"{path}.name")
        if "xp" not in entry:
            raise InputError(f"{path}.xp: required; missing values are not defaulted")
        xp = _exact(entry["xp"], f"{path}.xp", minimum=0)
        cap = max_creatures
        if "max_count" in entry:
            cap = min(cap, _integer(entry["max_count"], f"{path}.max_count", minimum=1))
        creatures.append({"id": creature_id, "name": name, "xp": xp, "cap": cap})
        _unsupported(entry, ROSTER_KEYS, path, unsupported)
    creatures.sort(key=lambda creature: creature["id"])

    multipliers = None
    if "multipliers" in data:
        raw = data["multipliers"]
        if not isinstance(raw, list) or not raw:
            raise InputError("$.multipliers: when supplied, must be a non-empty array of count ranges")
        multipliers = []
        for index, entry in enumerate(raw):
            path = f"$.multipliers[{index}]"
            if not isinstance(entry, dict):
                raise InputError(f"{path}: expected an object")
            for key in ("min_count", "max_count", "multiplier"):
                if key not in entry:
                    raise InputError(f"{path}.{key}: required (use null max_count for an open-ended range)")
            low = _integer(entry["min_count"], f"{path}.min_count", minimum=1)
            high = None if entry["max_count"] is None else _integer(entry["max_count"], f"{path}.max_count", minimum=low)
            factor = _exact(entry["multiplier"], f"{path}.multiplier", positive=True)
            multipliers.append({"min_count": low, "max_count": high, "multiplier": factor})
            _unsupported(entry, MULTIPLIER_KEYS, path, unsupported)
        for count in range(1, max_creatures + 1):
            matches = [m for m in multipliers if m["min_count"] <= count and (m["max_count"] is None or count <= m["max_count"])]
            if len(matches) != 1:
                problem = "is not covered" if not matches else "is covered by more than one range"
                raise InputError(f"$.multipliers: creature count {count} {problem}; ranges must cover 1..max_creatures exactly once")

    return {
        "rules_version": rules_version,
        "members": members,
        "order": order,
        "budgets": budgets,
        "max_creatures": max_creatures,
        "max_results": max_results,
        "creatures": creatures,
        "multipliers": multipliers,
        "unsupported": unsupported,
    }


def _count_combinations(caps, max_total):
    # ways[t] = number of count vectors (over processed creatures) totalling t creatures.
    ways = [1] + [0] * max_total
    for cap in caps:
        updated = [0] * (max_total + 1)
        for total, count in enumerate(ways):
            if count:
                for extra in range(0, min(cap, max_total - total) + 1):
                    updated[total + extra] += count
        ways = updated
    return sum(ways[1:])


def _multiplier_for(count, multipliers):
    if multipliers is None:
        return Fraction(1)
    for entry in multipliers:
        if entry["min_count"] <= count and (entry["max_count"] is None or count <= entry["max_count"]):
            return entry["multiplier"]
    raise AssertionError("validated multiplier coverage")


def _enumerate(creatures, max_total):
    counts = [0] * len(creatures)

    def walk(index, remaining):
        if index == len(creatures):
            if remaining < max_total:
                yield tuple(counts)
            return
        for count in range(0, min(creatures[index]["cap"], remaining) + 1):
            counts[index] = count
            yield from walk(index + 1, remaining - count)
        counts[index] = 0

    yield from walk(0, max_total)


def analyze(data):
    """Return a JSON-serializable budget report built only from supplied values."""
    parsed = _validate(data)
    creatures, budgets, multipliers = parsed["creatures"], parsed["budgets"], parsed["multipliers"]

    search_size = _count_combinations([creature["cap"] for creature in creatures], parsed["max_creatures"])
    if search_size > SEARCH_LIMIT:
        raise InputError(
            f"search space has {search_size} combinations, above the tool limit of {SEARCH_LIMIT}; "
            "lower $.limits.max_creatures, add max_count values, or shorten $.roster"
        )

    bands = [[] for _ in budgets]
    above_highest = 0
    for vector in _enumerate(creatures, parsed["max_creatures"]):
        count = sum(vector)
        raw_xp = sum(creature["xp"] * amount for creature, amount in zip(creatures, vector))
        factor = _multiplier_for(count, multipliers)
        compared = raw_xp * factor
        for index, budget in enumerate(budgets):
            lower = budgets[index - 1]["total"] if index else None
            if compared <= budget["total"] and (lower is None or compared > lower):
                key = tuple((creature["id"], amount) for creature, amount in zip(creatures, vector) if amount)
                bands[index].append((-compared, count, key, vector, raw_xp, factor, compared))
                break
        else:
            above_highest += 1

    difficulty_bands = []
    for index, budget in enumerate(budgets):
        matches = sorted(bands[index], key=lambda item: item[:3])
        combinations = []
        for _, count, _, vector, raw_xp, factor, compared in matches[: parsed["max_results"]]:
            combinations.append({
                "creatures": [
                    {"id": creature["id"], "name": creature["name"], "count": amount, "xp_each": _out(creature["xp"])}
                    for creature, amount in zip(creatures, vector) if amount
                ],
                "creature_count": count,
                "raw_xp": _out(raw_xp),
                "multiplier": None if multipliers is None else _out(factor),
                "compared_xp": _out(compared),
                "budget_used_fraction": None if budget["total"] == 0 else _out(compared / budget["total"]),
            })
        difficulty_bands.append({
            "label": budget["label"],
            "band": {
                "compared_xp_above": None if index == 0 else _out(budgets[index - 1]["total"]),
                "compared_xp_at_most": _out(budget["total"]),
            },
            "total_matches": len(matches),
            "shown": len(combinations),
            "truncated": len(matches) > len(combinations),
            "combinations": combinations,
        })

    notes = [
        "Arithmetic only: this report never declares an encounter fair, safe, or balanced.",
        "All budgets, creature XP, and multipliers come from the supplied input; no published tables are bundled or inferred.",
        "rules_version is recorded for context only and is not used to load tables.",
        "Each combination is placed in the lowest band whose budget it does not exceed (above the previous band's budget).",
        "Combinations are sorted by compared XP (highest first), then fewer creatures, then creature IDs.",
        "Terrain, action economy, creature abilities, and party resources are not modeled.",
    ]
    return {
        "rules_version": parsed["rules_version"],
        "inputs_used": {
            "party": parsed["members"],
            "difficulty_order": parsed["order"],
            "roster_ids": [creature["id"] for creature in creatures],
            "limits": {"max_creatures": parsed["max_creatures"], "max_results_per_band": parsed["max_results"]},
            "multipliers_applied": multipliers is not None,
            "multipliers": None if multipliers is None else [
                {"min_count": m["min_count"], "max_count": m["max_count"], "multiplier": _out(m["multiplier"])}
                for m in multipliers
            ],
        },
        "party_budget": [
            {
                "label": budget["label"],
                "per_character": [
                    {"id": row["id"], "level": row["level"], "xp": _out(row["xp"])} for row in budget["per_character"]
                ],
                "total": _out(budget["total"]),
            }
            for budget in budgets
        ],
        "difficulty_bands": difficulty_bands,
        "combinations_examined": search_size,
        "combinations_above_highest_budget": above_highest,
        "unsupported_input_fields": parsed["unsupported"],
        "notes": notes,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, help="path to a user-supplied JSON budget request")
    parser.add_argument("-o", "--output", type=Path, help="write JSON here instead of stdout")
    args = parser.parse_args(argv)
    try:
        with args.input.open(encoding="utf-8") as source:
            result = analyze(json.load(source))
        rendered = json.dumps(result, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, json.JSONDecodeError, InputError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    main()
