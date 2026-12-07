# Campaign workspace and site templates

These templates provide starting files, not active services or access
controls. Install them in the appropriate destination rather than under
`.github/` as a whole.

| Template | Destination and purpose |
|---|---|
| [Campaign starter](campaign-starter/) | Empty DM-only workspace at a campaign repository's root |
| [Player starter](player-starter/) | Separate player-accessible workspace with reviewed information |
| [Campaign player site](campaign-player-site/) | Static player hub under the player repository's `docs/` |

## First steps

Pick a fresh destination and preview the desired template with the
[selective installer](../../tools/campaign-starter/README.md). For example,
use `--profile campaign-creation --starter` for a DM workspace, or
`--player-starter --player-site` for a separate player workspace and site.
Review the preview before repeating it with `--apply`.

The site must be reviewed for public release and Pages must be enabled
separately. Do not copy DM secrets or repository history into a player
repository.
