# Campaign health check skill

[`SKILL.md`](SKILL.md) instructs Copilot to run the Campaign Health kit's
local metadata checker and summarize its findings. It needs the
[Campaign Health kit](../../session-kits/campaign-health/README.md), Python
3.11 or newer, and a DM-maintained manifest.

## Install and try it

From the library root, preview both resources in a fresh private DM workspace:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile campaign-maintenance --kit campaign-maintenance/campaign-health \
  --skill campaign-maintenance/campaign-health-check
```

Review the preview and repeat with `--apply`. Prepare your own manifest as
described by the kit, then ask Copilot for a campaign health check. Results
describe supplied metadata and file references, not story quality or player
enjoyment; keep the report private.
