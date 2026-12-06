# Changelog

User-facing changes to this library are recorded here. Work under **Unreleased**
is not a published release. See the [release guide](./RELEASING.md) for pinning
instructions and the maintainer checklist.

## Unreleased

### Added

- A changelog and guide for pinning library snapshots and preparing tagged
  releases.
- A Campaign Playtester agent and kit that runs player-persona playthroughs of
  a whole campaign and files a parent issue with one sub-issue per finding,
  each with potential solutions. It works as a chat prompt, a custom agent,
  or an optional GitHub Agentic Workflow. A demo report shows a run on
  `examples/first-campaign`, which now includes a short, deliberately flawed
  draft campaign. Images of the draft issues are in
  `examples/first-campaign/campaign/playtest-issues/` and linked from a demo
  section on the catalog site. The demo issues are filed in the
  `beardofedu/awesome-dnd-campaign-playtest-example` repository.

## Unversioned baseline

The starting point for this changelog is commit
[`29185b15b1b6`](https://github.com/beardofedu/awesome-dnd-copilot/commit/29185b15b1b641d69815c71c7fab2dc7abda7e1a).
No tags or GitHub releases existed when this baseline was recorded. This is
not a retroactive release, and earlier work has not been assigned versions or
release dates.

This snapshot already includes:

- Campaign creation, maintenance, and session-running instructions, custom
  agents, and session kits.
- The selective campaign installer, DM and player workspace templates,
  player-site scaffold, and session-note importer workflow templates.
- Deterministic checks and contribution, compatibility, licensing, and
  attribution guidance.

For detailed pre-changelog changes, consult the
[commit history at this baseline](https://github.com/beardofedu/awesome-dnd-copilot/commits/29185b15b1b641d69815c71c7fab2dc7abda7e1a/).
