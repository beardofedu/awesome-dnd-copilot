---
description: Guide to the campaign-creation custom agents.
tools: [] # This folder guide does not invoke tools.
---

# Campaign creation agents

Choose an agent for the task; these are reusable Copilot custom agents, not
automatic services. This README is a guide and must not be installed as an
agent.

| Agent | Use it to |
|---|---|
| [World Builder](world-builder.md) | Develop geography, history, factions, and culture |
| [NPC Creator](npc-creator.md) | Create personalities, motivations, secrets, and roleplaying hooks |
| [Adventure Designer](adventure-designer.md) | Plan adventures, quests, and meaningful choices |
| [Adventure Playtester](adventure-playtester.md) | Review a bounded adventure for brittle paths and blocked objectives |
| [Session Zero](session-zero.md) | Facilitate a shared brief from information the group supplies |
| [Character Builder](character-builder.md) | Help a player build a level-one character |

## Install and try one

From the library root, choose a fresh destination in your campaign repository:

```bash
CAMPAIGN_REPO=/path/to/campaign
mkdir -p "$CAMPAIGN_REPO/.github/agents"
cp campaign-creation/agents/world-builder.md "$CAMPAIGN_REPO/.github/agents/"
```

Select **World Builder** in a supported Copilot surface and provide the
campaign's tone and rules edition. Review proposed details before treating
them as canon. Copy other selected agent files individually; do not overwrite
existing agents. See the [placement guide](../../README.md#installation-destinations-and-activation)
and [compatibility guide](../../COMPATIBILITY.md).
