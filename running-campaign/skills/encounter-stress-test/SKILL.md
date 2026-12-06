---
name: encounter-stress-test
description: Run deterministic, assumption-driven arithmetic (hit chance, damage per round, rounds to down) on a user-supplied encounter JSON with the encounter-stress-tester kit. Use when asked how swingy or deadly an encounter might be. Requires the encounter-stress-tester session kit.
metadata:
  requires-kit: encounter-stress-tester
---

# Encounter stress test

Runs the encounter-stress-tester kit's standard-library CLI on an encounter
the user supplies. It does arithmetic on the user's numbers only. It bundles no
monster stats or XP tables and doesn't classify difficulty.

## Requirements

The encounter-stress-tester session kit must be installed at
`.github/session-kits/encounter-stress-tester/`. If it's missing, stop and say
so.

## Steps

1. Build or read the encounter JSON. Follow the input contract in
   `.github/session-kits/encounter-stress-tester/README.md` and start from
   `input.example.json`. Every value must come from the user or their own
   materials; ask for anything missing instead of inventing stats. Record the
   rules edition (`2014` or `2024`) the user confirms.
2. Run:

   ```sh
   python3 .github/session-kits/encounter-stress-tester/encounter_stress_tester.py encounter.json
   ```

3. Explain the results in plain language: who likely acts first in damage
   terms, rough rounds until a character or monster goes down, and the widest
   ranges. Say clearly which estimates couldn't be made because inputs were
   missing.
4. For tactical suggestions, follow
   `.github/session-kits/encounter-stress-tester/ai-tactical-review.prompt.md`.
5. Present the numbers as broad estimates, not predictions. Don't save the
   encounter file unless the user asks.
