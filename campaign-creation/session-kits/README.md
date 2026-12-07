# Campaign creation session kits

Each kit packages a particular task with its own inputs, prompts, examples,
and setup guide. The kits are independent.

| Kit | Purpose |
|---|---|
| [Session Zero](session-zero/) | Draft a shared campaign brief and proposed instructions from sanitized group input |
| [Adventure Playtester](adventure-playtester/) | Review a bounded adventure for player-choice and resilience problems |

## First steps

Choose a kit and read its README for its audience and prerequisites. From the
library root, install a selected kit into a fresh campaign destination:

```bash
CAMPAIGN_REPO=/path/to/campaign
mkdir -p "$CAMPAIGN_REPO/.github/session-kits"
cp -R campaign-creation/session-kits/session-zero "$CAMPAIGN_REPO/.github/session-kits/"
```

Use the copied kit's README next. Copying it does not create an automation,
run a prompt, or approve its output. The [kit catalog](../../session-kits.md)
covers the other campaign phases.
