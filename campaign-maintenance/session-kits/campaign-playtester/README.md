# Campaign Playtester kit

A DM-only kit that playtests an entire campaign on paper and turns what it
finds into GitHub issues. It runs five player personas from the opening hook to
the finale: the Optimizer, the Chaos Agent, the Cautious Party, the Wanderer,
and the Unlucky Table. It finds clue-chain bottlenecks, fragile NPC
dependencies, dead ends, contradictions across files, progression gaps, and
loose threads. It then files one parent report issue with one sub-issue per
finding. Each sub-issue includes evidence, the personas that hit it, and two or
three potential solutions for the DM to choose from.

It never edits campaign files or changes canon. It never comments on, edits, or
closes an existing issue. Persona runs are thought experiments, not a
replacement for real playtesting.

Use [Adventure Playtester](../../../campaign-creation/session-kits/adventure-playtester/README.md)
to review a single adventure in a PR. Use this kit to review the whole
campaign.

## Privacy first

Findings are full of spoilers. Issues are visible to everyone who can read the
repository, so run this kit only in a repository restricted to the DM and
trusted co-DMs. Labels and titles are not access controls.

## Copy into a campaign repository

Copy this folder to `.github/session-kits/campaign-playtester/`. Then create
the labels the issues use:

```bash
for label in playtest playtest:report playtest:finding \
  playtest:clue-chain playtest:npc-dependency playtest:agency playtest:hook \
  playtest:continuity playtest:progression playtest:pacing playtest:rules \
  playtest:loose-thread playtest:endgame playtest:tone \
  severity:blocker severity:major severity:minor severity:question; do
  gh label create "$label" --force
done
```

## Three ways to run it

All three follow [`review-contract.md`](review-contract.md), so they produce
the same personas, categories, labels, and issue shapes.

### 1. Chat prompt (manual, no setup)

Give Copilot Chat both `campaign-playtester.prompt.md` and `review-contract.md`
as instructions. Then supply the repository, the campaign folder, a full commit
SHA, and the rules version. The prompt reviews first and shows every issue as a
draft. It files issues only after you reply **file issues**. If Copilot can't create
issues in your environment, you keep the drafts to file yourself.

### 2. Custom agent

Copy `campaign-maintenance/agents/campaign-playtester.md` from this library to
`.github/agents/` and select **Campaign Playtester** in Copilot. It runs the
same chat flow, including the approval step, and needs the GitHub tool to
search for duplicates and file issues.

### 3. GitHub Agentic Workflow (on demand in Actions)

`campaign-playtest.workflow.md` is a [GitHub Agentic Workflow](https://github.github.com/gh-aw/)
that runs the review in GitHub Actions. The agent has read-only access.
Issues are created by the gh-aw safe-outputs job, which allows only the
contract's labels and at most 16 issues (1 parent plus up to 15 findings).

1. Install the CLI: `gh extension install github/gh-aw`.
2. Copy the file to `.github/workflows/campaign-playtest.md`.
3. Compile it with `gh aw compile`. Commit both the `.md` file and the
   generated `.lock.yml` file.
4. Set up the Copilot engine secret, as described in the gh-aw quick start.
5. Run **Campaign playtest** from the Actions tab with the campaign folder,
   rules version, and personas. Alternatively, run
   `gh aw run campaign-playtest`.

The workflow ships with `staged: true`, so the first runs only preview the
issues in the run summary. When the preview looks right, delete that line,
recompile, and run again to file real issues.

Before the agent starts, a deterministic step checks the folder path. It
rejects absolute paths, `..`, and hidden folders, and it enforces the
60-file / 400,000-character cap. If a check fails, the run ends with a `noop`
explaining why.

## Deduplication across runs

Each sub-issue body carries a hidden
`<!-- playtest-fingerprint: category:path/to/file.md:heading -->` marker. Later runs
search open `playtest` issues for these markers. If a finding is already
tracked, it is listed under "Already tracked" in the new report instead of
being filed again. When you fix a finding, close its issue so a future
regression can be filed again.

## Demo: the first-campaign walkthrough

[`example-report.md`](example-report.md) is a demo run on
[`examples/first-campaign`](../../../examples/first-campaign/README.md). That
folder holds the library's fictional walkthrough and a short, deliberately
flawed draft campaign. The report shows the parent issue and the ten
sub-issues the playtester drafted, with evidence that cites the campaign's
files at a pinned commit. Images of every draft issue are in
[`examples/first-campaign/campaign/playtest-issues/`](../../../examples/first-campaign/campaign/README.md#playtest-issue-images)
and on the library's catalog site. The same issues are filed in
[awesome-dnd-campaign-playtest-example](https://github.com/beardofedu/awesome-dnd-campaign-playtest-example/issues), starting with the
[parent report](https://github.com/beardofedu/awesome-dnd-campaign-playtest-example/issues/1). To try the workflow yourself, copy that folder into
a private test repository and run it with `campaign_path` set to the copied
folder. Keep `staged: true` for the trial.

## Contents

| File | Purpose |
|---|---|
| `campaign-playtester.prompt.md` | Chat prompt: review first, file issues only after DM approval |
| `review-contract.md` | Shared rules: bounds, personas, categories, labels, dedupe, and issue templates |
| `campaign-playtest.workflow.md` | GitHub Agentic Workflow that files the report and sub-issues through safe outputs |
| `example-report.md` | Demo run on `examples/first-campaign`: the parent issue and sub-issue drafts |

## Rules and evidence

D&D 5e is the default ruleset. If mechanics matter and the campaign does not
say whether it uses the 2014 or 2024 rules, the review records a `Question`
finding instead of guessing. Every finding cites `path:line` evidence. Missing
context is reported as a question, not as a confirmed defect.
