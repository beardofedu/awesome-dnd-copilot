---
name: player-safe-export-check
description: Verify a local player-safe export against its manifest with the player-safe-release kit's validator before sharing it with players. Use when asked to check or validate a player export. Requires the player-safe-release session kit.
metadata:
  requires-kit: player-safe-release
---

# Player-safe export check

Runs the player-safe-release kit's validator, which checks the export
manifest's format and that every listed file's bytes match exactly.

## Requirements

The player-safe-release session kit must be installed at
`.github/session-kits/player-safe-release/` in the player repository. If it's
missing, stop and say so.

## Steps

1. Run from the player repository root:

   ```sh
   python3 .github/session-kits/player-safe-release/validate_export.py .
   ```

2. Report the result. If validation fails, list each problem and the file it
   concerns.
3. A passing check confirms only that files match the manifest. It doesn't
   prove the content is safe for players. For a content review, follow
   `.github/session-kits/player-safe-release/secret-risk-review.prompt.md`.
4. Don't publish, push, or edit exported files unless the DM asks. If you
   suspect unapproved DM material, stop and don't repeat it.
