# Fictional approved-export files

[`session-01.md`](session-01.md) is a fictional player-facing session update.
This README and the session update are both listed in the
[example manifest](../player-safe-export.manifest.json) with their exact
SHA-256 digests.

## First steps

From this `approved-export/` directory, validate the complete example:

```bash
python3 ../../validate_export.py ..
```

Any edit to either sample file requires reviewing its new bytes and updating
its manifest digest. Real releases need only the files the DM explicitly
reviews and approves; this sample README is not required. See the
[player-safe release guide](../../README.md).
