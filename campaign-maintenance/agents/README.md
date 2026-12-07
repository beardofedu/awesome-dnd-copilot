---
description: Guide to the campaign-maintenance custom agents.
tools: [] # This folder guide does not invoke tools.
---

# Campaign maintenance agents

Choose an agent for the task. This README is a folder guide, not an agent to
install. Most agents are DM-facing; Level-up Advisor is for players.

| Agent | Use it to |
|---|---|
| [Lore Keeper](lore-keeper.md) | Check new ideas against established campaign facts |
| [Session Notes](session-notes.md) | Turn notes into session records and recaps |
| [Campaign Tracker](campaign-tracker.md) | Track arcs, open threads, and campaign progress |
| [Notes Analysis](notes-analysis.md) | Analyze session notes posted in an issue |
| [Canon Consistency](canon-consistency.md) | Review proposed changes against approved canon |
| [Character Arc Weaver](character-arc-weaver.md) | Propose hooks from player-approved character goals |
| [Campaign Playtester](campaign-playtester.md) | Simulate campaign paths and, after approval, file playtest issues |
| [Level-up Advisor](level-up-advisor.md) | Help a player consider character advancement |

## Install and try one

From the library root, copy a selected agent to a fresh destination:

```bash
CAMPAIGN_REPO=/path/to/private-dm-campaign
mkdir -p "$CAMPAIGN_REPO/.github/agents"
cp campaign-maintenance/agents/session-notes.md "$CAMPAIGN_REPO/.github/agents/"
```

Select **Session Notes** in a supported Copilot surface and provide authorized
notes. Review the result before updating canon or sharing a recap. Install
Level-up Advisor separately in a player workspace; do not grant players access
to DM notes. See the [placement guide](../../README.md#installation-destinations-and-activation).
