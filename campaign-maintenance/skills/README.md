# Campaign maintenance skills

These Copilot Agent Skills wrap deterministic checks from installed session
kits. Each skill's `SKILL.md` describes when to use it and which kit it needs.

| Skill | Required kit | Purpose |
|---|---|---|
| [Campaign health check](campaign-health-check/) | [Campaign Health](../session-kits/campaign-health/) | Report gaps in supplied metadata |
| [Canon check](canon-check/) | [Canon Consistency](../session-kits/canon-consistency/) | Validate a canon manifest's structure |
| [Player-safe export check](player-safe-export-check/) | [Player-safe Release](../session-kits/player-safe-release/) | Compare exported files with their manifest |

## First steps

Choose a skill, read its README and `SKILL.md`, and install the whole skill
folder under `.github/skills/<skill>/` along with its required kit under
`.github/session-kits/<kit>/`. The
[selective installer](../../tools/campaign-starter/README.md) previews these
selections and checks kit dependencies.

Checks report only what their inputs and contracts support; they do not
approve canon or prove player safety. Keep private campaign material in a
DM-only repository.
