# Player-safe export check skill

[`SKILL.md`](SKILL.md) instructs Copilot to run the
[Player-safe Release kit](../../session-kits/player-safe-release/README.md)
validator against files already present in a player repository.

## Install and try it

From the library root, preview the skill and required kit in a fresh, separate
player workspace:

```bash
PLAYER_REPO=/path/to/new-player-campaign
mkdir -p "$PLAYER_REPO"
python3 tools/campaign-starter/install.py "$PLAYER_REPO" \
  --player-starter --kit campaign-maintenance/player-safe-release \
  --skill campaign-maintenance/player-safe-export-check
```

Review the preview and repeat with `--apply`. Follow the kit's manual review
and transfer process, then ask Copilot to check the local export. Matching
digests do not authenticate the approver or prove the content is safe; the DM
must review the exact files and intended audience.
