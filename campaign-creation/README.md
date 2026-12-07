# Campaign creation

Start a world, adventure, character, or shared campaign brief. Most resources
are for a DM workspace; Session Zero is shared-table guidance and Character
Builder is player-facing.

| Resource | Purpose |
|---|---|
| [`copilot-instructions.md`](copilot-instructions.md) | Creation-focused repository instruction profile |
| [`agents/`](agents/) | World, adventure, NPC, character, and session-zero agents |
| [`prompts/`](prompts/) | Reusable quick-NPC and one-shot prompts |
| [`session-kits/`](session-kits/) | Session-zero and adventure-playtest kits |
| [`templates/`](templates/) | Separate DM workspace, player workspace, and player-site starters |

## First steps

From the library root, preview a fresh private DM workspace with one profile
and one agent:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile campaign-creation --agent campaign-creation/world-builder.md --starter
```

Review the preview, then repeat the command with `--apply`. Fill in
`campaign.md`, including the agreed rules edition. Follow each selected
resource's README; copying files does not activate a workflow or publish a site.
Keep DM secrets in a repository that players cannot read. See the
[installer guide](../tools/campaign-starter/README.md) for other selections.
