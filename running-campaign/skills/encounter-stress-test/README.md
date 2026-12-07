# Encounter stress test skill

[`SKILL.md`](SKILL.md) instructs Copilot to run the
[Encounter Stress Tester kit](../../session-kits/encounter-stress-tester/README.md)
on user-supplied encounter numbers. The skill is a wrapper; the Python
estimator lives in the kit.

## Install and try it

From the library root, preview both resources in a fresh DM workspace:

```bash
CAMPAIGN_REPO=/path/to/new-private-campaign
mkdir -p "$CAMPAIGN_REPO"
python3 tools/campaign-starter/install.py "$CAMPAIGN_REPO" \
  --profile running-campaign --kit running-campaign/encounter-stress-tester \
  --skill running-campaign/encounter-stress-test
```

Review the preview and repeat with `--apply`. Provide the confirmed 2014 or
2024 rules edition and your own encounter numbers, then ask Copilot to run a
stress test. Its estimates omit many combat factors and are not predictions or
guarantees of safety.
