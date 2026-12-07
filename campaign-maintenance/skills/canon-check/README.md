# Canon check skill

[`SKILL.md`](SKILL.md) instructs Copilot to validate a canon facts manifest
with the [Canon Consistency kit](../../session-kits/canon-consistency/README.md).
The check verifies structure and references, not truth or contradictions.

## Install and try it

From the library root, preview both resources in a fresh DM workspace:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile campaign-maintenance --kit campaign-maintenance/canon-consistency \
  --skill campaign-maintenance/canon-check
```

Review the preview and repeat with `--apply`. Prepare a `canon/facts.json`
manifest using the kit guide, then ask Copilot to validate it. The bundled
example is fictional, not approved campaign canon; a human must review
content separately.
