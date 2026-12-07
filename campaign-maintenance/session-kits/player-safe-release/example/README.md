# Fictional player-safe export example

This directory is a sample player-repository fixture, not a real approved
campaign release.

| File or folder | Purpose |
|---|---|
| [`player-safe-export.manifest.json`](player-safe-export.manifest.json) | Fictional approval details and SHA-256 digests |
| [`approved-export/`](approved-export/) | The exact sample files covered by the manifest |

## First steps

From this `example/` directory, validate the fixture:

```bash
python3 ../validate_export.py .
```

Both sample files in `approved-export/`, including its README, must match the
manifest. For a real release, the DM reviews and lists only the actual files
approved for transfer; a README is not required. A passing digest check does
not authenticate approval or prove that content is safe to share. Follow the
[release guide](../README.md).
