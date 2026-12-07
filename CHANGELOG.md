# Changelog

User-facing changes to this library are recorded here. Work under **Unreleased**
is not a published release. See the [release guide](./RELEASING.md) for pinning
instructions and the maintainer checklist.

## Unreleased

### Added

- Folder-specific README guides covering contents, installation, and first
  steps throughout the library, including contributor and test directories.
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
- Prompt files: one-shot outline, quick NPC, session recap, quick loot,
  tavern or shop, and scene description. Install them to `.github/prompts/`.
- Agent Skills, installed to `.github/skills/`:
  - `srd-lookup` looks up SRD 5.1 (2014) or SRD 5.2 (2024) text through the
    Open5e API, with CC BY 4.0 attribution.
  - `encounter-budget` and `treasure-generator` work from your own budget and
    treasure tables. No published tables are bundled.
  - `encounter-stress-test`, `canon-check`, `campaign-health-check`, and
    `player-safe-export-check` run existing kit scripts.
- Player-facing Character Builder and Level-up Advisor agents.
- Handoff buttons between related agents in VS Code's Local agent harness.
- An agent lint (`tools/agent-lint/`) that runs in CI and checks agent front
  matter, tool names, handoff targets, prompt files, and skills.
- Prompt-regression contracts for the Character Arc Weaver, Continuity
  Dashboard, and Player Submissions DM-review samples.
- Installer `--prompt` and `--skill` options. The catalog lists prompt files
  and skills.

### Changed

- Every agent now has a `name` and an explicit tool list. Agents that used a
  bare `github` tool, which Copilot ignored, now name specific GitHub MCP
  tools. Agents that had `tools: []` but were told to read files can now read
  them. Session Zero keeps no tools on purpose.
- Campaign Playtester sets `disable-model-invocation: true`, so Copilot runs it
  only when you select it.
- Nine older agents gained guidance on citing campaign files, labeling drafts
  as proposed, not editing canon, and keeping DM secrets out of player-facing
  output.
- Instruction profiles and agents read a **Ruleset and edition** line (D&D 5e
  2014 or 2024) from `campaign.md` and ask when it's missing.

**Migration:** if you copied agents earlier, recopy them to pick up the tool
fixes. Fill in the **Ruleset and edition** line in your `campaign.md`.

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
