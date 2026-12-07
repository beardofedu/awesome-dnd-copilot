# Running a campaign

Use these resources to prepare and run live sessions: narrate scenes, improvise
NPCs and encounters, and estimate arithmetic from numbers you supply.

| Resource | Purpose |
|---|---|
| [`copilot-instructions.md`](copilot-instructions.md) | Session-running repository instruction profile |
| [`agents/`](agents/) | Dungeon Master, NPC Voice, and Encounter Improv agents |
| [`prompts/`](prompts/) | Reusable loot, scene, and location prompts |
| [`session-kits/`](session-kits/) | DM Session Cockpit and Encounter Stress Tester |
| [`skills/`](skills/) | Rules lookup and deterministic encounter or treasure tools |

## First steps

From the library root, preview a fresh private DM workspace with one prompt:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile running-campaign --prompt running-campaign/quick-loot.prompt.md --starter
```

Review the preview, repeat with `--apply`, and record your rules edition in
`campaign.md`. In a supported VS Code chat, try `/quick-loot` with your own
context. Review suggestions before use; no tool guarantees balanced
encounters or publishes campaign material.
