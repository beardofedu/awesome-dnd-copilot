# Library tools

These contributor and setup tools work locally; copying them does not create
a GitHub repository or activate a service.

| Tool | Purpose |
|---|---|
| [Agent lint](agent-lint/) | Check agent, prompt-file, and skill conventions |
| [Campaign starter](campaign-starter/) | Preview and selectively install committed campaign resources |
| [Prompt regression](prompt-regression/) | Check deterministic output contracts and fictional fixtures |

## First steps

Choose a tool and follow its README for prerequisites and commands. To see
available campaign resources from the library root, run:

```bash
python3 tools/campaign-starter/install.py --list
```

The installer reads committed resources and previews by default. Lint and
contract checks do not prove prompt quality, factual accuracy, or privacy.
