---
description: Guide to the session-running custom agents.
tools: [] # This folder guide does not invoke tools.
---

# Session-running agents

Choose an agent for live DM support. This README is a folder guide, not an
agent to install.

| Agent | Use it to |
|---|---|
| [Dungeon Master](dungeon-master.md) | Draft narration, scene details, and rulings support |
| [Encounter Improv](encounter-improv.md) | Create unexpected encounters and complications |
| [NPC Voice](npc-voice.md) | Develop in-character dialogue and reactions |

## Install and try one

From the library root, copy a selected agent to a fresh destination:

```bash
CAMPAIGN_REPO=/path/to/private-dm-campaign
mkdir -p "$CAMPAIGN_REPO/.github/agents"
cp running-campaign/agents/dungeon-master.md "$CAMPAIGN_REPO/.github/agents/"
```

Select **Dungeon Master** in a supported Copilot surface and provide the
scene, tone, and confirmed rules edition. Keep secret context in a DM-only
repository and review rulings and narration before using them. See the
[compatibility guide](../../COMPATIBILITY.md).
