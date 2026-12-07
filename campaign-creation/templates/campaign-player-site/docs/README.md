# Player-site pages

This folder is the static, fictional player-site scaffold. Install it as
`docs/` in a separate player repository; it needs no framework or build step.

| File | Purpose |
|---|---|
| [`index.html`](index.html) | Campaign overview and next-session information |
| [`party.html`](party.html) | Approved character summaries |
| [`journal.html`](journal.html) | Reviewed recaps, known quests, and theories |
| [`world.html`](world.html) | Places, people, and factions the party knows |
| [`rules.html`](rules.html) | Rules edition, house rulings, and authorized references |
| [`safety.html`](safety.html) | General table-safety procedures |
| [`assets/style.css`](assets/style.css) | Shared styling for the pages |
| `.nojekyll` | Disables Jekyll processing when these files are published |

## First steps

Replace the fictional examples with approved player-facing material. From
this `docs/` directory, preview locally:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000` and stop the server with Ctrl+C. Review every
file, link, and asset for public release before explicitly configuring Pages;
local preview does not publish anything. Keep DM secrets and personal
disclosures out of this repository.
