# Campaign maintenance

Keep an ongoing campaign's notes, canon, characters, and open threads
organized. Most resources are DM-facing; player-facing resources belong in a
separate repository containing only approved information.

| Resource | Purpose |
|---|---|
| [`copilot-instructions.md`](copilot-instructions.md) | Maintenance-focused repository instruction profile |
| [`agents/`](agents/) | Agents for notes, lore, continuity, character arcs, and playtesting |
| [`prompts/`](prompts/) | Reusable session-recap prompt |
| [`session-kits/`](session-kits/) | Independent review, continuity, journal, and release kits |
| [`skills/`](skills/) | Skills that run selected kit checks |
| [`actions/`](actions/) | Optional session-note importer workflows |

## First steps

From the library root, preview a fresh private DM workspace:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile campaign-maintenance --kit campaign-maintenance/session-bridge --starter
```

Review the preview, repeat with `--apply`, and read the installed kit's
README. Record the rules edition and keep observed events, proposals, and
approved canon distinct. The [quickstart](../QUICKSTART.md) walks through the
fictional example and explains the private DM/player boundary.
