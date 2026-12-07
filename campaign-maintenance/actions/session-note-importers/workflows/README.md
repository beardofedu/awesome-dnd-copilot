# Session-note workflow templates

Each YAML file is a separate, manually dispatched workflow template. They
remain inactive here; installing one in a campaign repository is an explicit
opt-in.

| Template | Source |
|---|---|
| [`discord.yml`](discord.yml) | One Discord channel |
| [`google-drive.yml`](google-drive.yml) | Google Docs in a selected Drive folder |
| [`microsoft-365.yml`](microsoft-365.yml) | Supported documents in a selected Microsoft 365 folder |
| [`onenote.yml`](onenote.yml) | Pages in a selected OneNote section |
| [`obsidian.yml`](obsidian.yml) | A Git-tracked Obsidian folder in the campaign repository |

## First steps

Follow the [package installation guide](../README.md) to copy the helper and
only the selected YAML files into a private DM repository. Review workflow
permissions, source consent, and provider-specific variables and secrets
before manually dispatching a small test import. Never put credentials in the
YAML or commit them to the repository.
