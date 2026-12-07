# Session-running prompts

These reusable VS Code chat commands help with focused at-the-table tasks.
They use the built-in agent rather than requiring a separately installed
custom agent.

| Prompt | Purpose |
|---|---|
| [`quick-loot.prompt.md`](quick-loot.prompt.md) | Suggest flavorful loot without bundled published tables |
| [`scene-description.prompt.md`](scene-description.prompt.md) | Draft a short read-aloud scene and DM-only notes |
| [`tavern-or-shop.prompt.md`](tavern-or-shop.prompt.md) | Create a location, proprietor, patrons, stock, and rumor |

## Install and try one

From the library root, copy the selected prompt to a fresh destination:

```bash
CAMPAIGN_REPO=/path/to/private-dm-campaign
mkdir -p "$CAMPAIGN_REPO/.github/prompts"
cp running-campaign/prompts/quick-loot.prompt.md "$CAMPAIGN_REPO/.github/prompts/"
```

In VS Code chat for that campaign, run `/quick-loot` and provide the
requested context. Adapt the result to your table; suggestions are not
automatic rewards or canon. See the
[compatibility guide](../../COMPATIBILITY.md) for prompt-file support.
