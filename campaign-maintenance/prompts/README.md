# Campaign maintenance prompts

[`session-recap.prompt.md`](session-recap.prompt.md) turns rough notes into a
DM record and a separate draft player recap. It uses the
[Session Notes](../agents/session-notes.md) custom agent.

## Install and try it

From the library root, copy the prompt and agent to fresh destinations in a
private DM campaign:

```bash
CAMPAIGN_REPO=/path/to/private-dm-campaign
mkdir -p "$CAMPAIGN_REPO/.github/prompts" "$CAMPAIGN_REPO/.github/agents"
cp campaign-maintenance/prompts/session-recap.prompt.md "$CAMPAIGN_REPO/.github/prompts/"
cp campaign-maintenance/agents/session-notes.md "$CAMPAIGN_REPO/.github/agents/"
```

In VS Code chat for that campaign, run `/session-recap` with authorized
notes. The player recap is a draft: review it for spoilers and personal
information before manually sharing it. Check the
[compatibility guide](../../COMPATIBILITY.md) for prompt-file support.
