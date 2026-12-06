---
name: srd-lookup
description: Look up D&D 5e rules text (spells, conditions, monsters, magic items, equipment, feats, classes, species, backgrounds, rules) in the openly licensed SRD 5.1 (2014) or SRD 5.2 (2024) and cite it with attribution, instead of answering rules questions from memory.
---

# SRD Lookup

Answer D&D 5e rules questions from the System Reference Document rather than memory. The bundled `srd_lookup.py` script queries the Open5e v2 API for only the SRD that matches the campaign's rules edition (SRD 5.1 for 2014, SRD 5.2 for 2024) and returns JSON with the matching records, a link to each record, and the Creative Commons attribution you must include when quoting.

## When to use

- A player or DM asks what a spell, condition, monster, magic item, weapon, armor, feat, background, species, class, or core rule does.
- You are about to state a rules detail (range, damage, save, duration, condition effect, stat block value) and need to confirm it.
- Someone asks how a rule differs between 2014 and 2024 (run one lookup per edition).

Do not use it for setting lore, homebrew, or content from non-SRD books.

## Inputs

- **Edition (required):** `2014` or `2024`. Read the **Ruleset and edition** line in the campaign's `campaign.md`, or the repository's Copilot instructions. If neither states the edition, ask the user; never assume one or mix editions.
- **Type (required):** one of `spells`, `conditions`, `creatures`, `rules`, `magicitems`, `items`, `weapons`, `armor`, `feats`, `backgrounds`, `species`, `classes`.
- **Name (required):** the thing to look up, such as `Grappled` or `Magic Missile`. An exact name match is tried first, then a "name contains" match.
- **Optional:** `--limit N` (default 5 results), `--timeout SECONDS` (default 15), `--max-chars N` (truncate long text; default 4000, `0` disables).

## Run

From the repository root:

```bash
python3 .github/skills/srd-lookup/srd_lookup.py --edition 2024 --type conditions Grappled
python3 .github/skills/srd-lookup/srd_lookup.py --edition 2014 --type spells "Magic Missile"
python3 .github/skills/srd-lookup/srd_lookup.py --edition 2024 --type creatures --limit 3 goblin
```

Exit codes: `0` results found, `1` no SRD match, `2` invalid arguments (for example a missing edition or unsupported type), `3` HTTP, network, timeout, or malformed-response error.

## Interpret the output

- `match` is `exact` or `contains`. For a `contains` match, confirm the intended record with the user when several plausible results come back.
- Quote briefly: give the relevant sentence or stat, then summarize. Name the source document (`document.name`) and edition.
- Always include the `attribution` string when you quote or closely paraphrase SRD text, and mention the `source_note` that Open5e is an unaffiliated third-party service.
- If the exit code is `1`, say the content is not in the SRD for that edition (many subclasses, monsters, spells, and items appear only in non-SRD books). Do not reconstruct or guess its text; suggest the user check their own books.
- If the exit code is `3`, report the error and that the rule could not be verified; do not fall back to answering from memory as if it were verified.
- Distinguish rules as written (the SRD text) from table rulings and house rules recorded in the campaign. Present house rules separately and label them as such.

## Limits

- Requires network access to `https://api.open5e.com`; only the query parameters (type, name, SRD document key) are sent.
- Open5e is a community-run, unaffiliated service. It can be unavailable, slow, or differ from the official SRD PDFs; for precise wording, check the official SRD at https://www.dndbeyond.com/srd.
- The agent needs a tool that can run commands (for example `execute`). Without one, give the user the exact command to run and interpret the JSON they paste back.
- Covers SRD 5.1 and SRD 5.2 only. No other editions, third-party documents, or non-SRD official books.
