# Campaign creation prompts

Prompt files are reusable VS Code chat commands for a focused task. They are
not custom-agent definitions.

| Prompt | Purpose | Required agent |
|---|---|---|
| [`npc-quick.prompt.md`](npc-quick.prompt.md) | Draft a compact NPC with a want, secret, voice, and hook | [NPC Creator](../agents/npc-creator.md) |
| [`one-shot-outline.prompt.md`](one-shot-outline.prompt.md) | Outline a one-shot with a hook, scenes, climax, and pacing | [Adventure Designer](../agents/adventure-designer.md) |

## Install and try one

From the library root, copy a selected prompt and its named agent to fresh
destinations:

```bash
CAMPAIGN_REPO=/path/to/campaign
mkdir -p "$CAMPAIGN_REPO/.github/prompts" "$CAMPAIGN_REPO/.github/agents"
cp campaign-creation/prompts/npc-quick.prompt.md "$CAMPAIGN_REPO/.github/prompts/"
cp campaign-creation/agents/npc-creator.md "$CAMPAIGN_REPO/.github/agents/"
```

In VS Code chat for that campaign, run `/npc-quick` and supply the requested
context. Review the draft against established canon. See the
[compatibility guide](../../COMPATIBILITY.md); other Copilot surfaces may not
support prompt files.
