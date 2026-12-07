# SRD Lookup skill

A GitHub Copilot [Agent Skill](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)
that lets agents answer D&D 5e rules questions by citing the openly licensed
System Reference Document instead of relying on memory. It honors the
campaign's chosen edition: 2014 rules use SRD 5.1, 2024 rules use SRD 5.2.
Lookups go through the [Open5e](https://open5e.com) v2 API.

In your own campaign repository, this folder belongs at
`.github/skills/srd-lookup/`.

| File | Purpose |
|---|---|
| `SKILL.md` | Skill definition: when to use it, inputs, how to run it, how to cite results |
| `srd_lookup.py` | Dependency-free Python 3.9+ command-line lookup tool that prints JSON |
| `tests/test_srd_lookup.py` | Offline unit tests (network calls are mocked) |
| `tests/README.md` | How to run the tests and their limits |

## Network and privacy

Each lookup sends one or two HTTPS GET requests to `api.open5e.com`. Only the
query string is sent: the content type, the name you searched for, and the SRD
document key (`srd-2014` or `srd-2024`). No campaign files, notes, or chat
content leave your machine. Open5e is an unaffiliated third-party service.

## Run locally

From this library's root:

```bash
python3 running-campaign/skills/srd-lookup/srd_lookup.py --edition 2024 --type conditions Grappled
python3 running-campaign/skills/srd-lookup/srd_lookup.py --edition 2014 --type spells "Magic Missile"
python3 running-campaign/skills/srd-lookup/srd_lookup.py --help
```

After installing into a campaign, use
`.github/skills/srd-lookup/srd_lookup.py` instead. `--edition` is required and
has no default; record "D&D 5e 2014" or "D&D 5e 2024" on the **Ruleset and
edition** line of your `campaign.md` so agents pick the right one.

Supported types: `spells`, `conditions`, `creatures`, `rules`, `magicitems`,
`items`, `weapons`, `armor`, `feats`, `backgrounds`, `species`, `classes`.

## Test

From this library's root (no network needed):

```bash
python3 -m unittest discover -s running-campaign/skills/srd-lookup/tests -p 'test_*.py' -v
```

## Limits

- Needs network access; results depend on Open5e's availability and data.
- Only SRD 5.1 and SRD 5.2 are queried. Content from non-SRD books (most
  subclasses, many monsters and items) returns "no results" by design.
- Agents need a command-running tool (for example `execute`) to use the
  script. Without one, run the command yourself and paste the JSON back.
- Open5e's data can differ from the official PDFs. Check
  https://www.dndbeyond.com/srd when exact wording matters.

## Licensing

This folder contains no SRD text; the test fixtures use short placeholder
strings. Text the script retrieves comes from the System Reference Document
5.1 or 5.2 by Wizards of the Coast LLC, licensed under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode).
The script returns the official attribution statement for the SRD version
used; keep it with any SRD text you quote or publish.
