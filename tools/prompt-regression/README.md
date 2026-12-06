# Deterministic prompt regression contracts

Run from the repository root with Python 3 and no installed dependencies:

```bash
python3 -m unittest discover -s tools/prompt-regression/tests -v
python3 tools/prompt-regression/run.py
```

The runner discovers `fixtures/*.json` without knowing about pull requests or
other not-yet-merged work. Each fixture declares `expected: "pass"` or
`"fail"` and failing cases name an `expectedError` fragment, so unrelated
validation failures do not mask a regression. A fixture can extend
an accepted fixture (for example `accepted-party-journal.json`,
`accepted-character-arc-weaver.json`, `accepted-continuity-dashboard.json` or
`accepted-dm-review.json`) by setting JSON-style paths under `set`. To check
a single fixture as if it were accepted output, use:

```bash
python3 tools/prompt-regression/run.py --check-fixture accepted-party-journal.json
```

The same command against a deliberately failing fixture must exit nonzero:

```bash
python3 tools/prompt-regression/run.py --check-fixture fail-observation-proposal-mix.json
```

The runner also loads and checks the committed sample outputs, their paths,
and their references:

| Kit | Sample checked by default |
|---|---|
| Session Bridge | `campaign-maintenance/session-kits/session-bridge/state.example.json` |
| Party Journal | `campaign-maintenance/session-kits/party-journal/state.example.json` |
| DM Session Cockpit | `running-campaign/session-kits/dm-session-cockpit/state.example.json` |
| Character Arc Weaver | `campaign-maintenance/session-kits/character-arc-weaver/sample.output.json` |
| Continuity Dashboard | `campaign-maintenance/session-kits/continuity-dashboard/state.example.json` |
| Player Submissions DM review | `campaign-maintenance/session-kits/player-submissions/dm-review/sample-draft.json` |

Faction & World Clocks has its own `validate_state.py` and is not duplicated
here. Reference records in synthetic
fixtures declare observation or proposal status. The checker verifies that
fact-like output fields cite a provided observation and proposal fields cite a
provided proposal. This checks references and category boundaries, **not**
whether a citation actually supports the statement.

The kit-specific checks cover required output members, kit/audience matching,
import incompatibilities, schema version, IDs, numeric bounds, enumerated
statuses, combat references and inventory/voter constraints relevant to each
kit. Each added kit's checks come only from its own prompt/README contract:

- **Character Arc Weaver** (`automation.prompt.md`): no extra top-level keys;
  DM audience; `draft` status; positive issue number; revision token format
  (`body=…;comments=…;files=…` or `unknown`, comments sorted by numeric ID,
  files by path); `ruleset` is `D&D 5e 2014`, `D&D 5e 2024` or null; goal and
  quest sources cite provided observation references; every hook links an
  approved character/goal and listed quests, and its `sourceRefs` include the
  goal source and every linked quest source; two or three hooks per goal (zero
  only when a conflict is recorded); every listed quest is used by a hook;
  unique quest/hook IDs.
- **Continuity Dashboard** (README version-1 contract): exact properties at
  every level; DM audience; `sample`/`draft`/`approved` status; ID syntax and
  global uniqueness across sources and record collections; full lowercase
  commit SHAs; safe relative source paths and unique path/commit pairs; real
  dates and UTC timestamps; nullable fields; status enums; nonempty, unique
  `refs` whose `sourceId` names a source in the same state; conflicts with at
  least two alternatives; request body length; campaign name null only for an
  empty board.
- **Player Submissions DM review** (`dm-review/automation.prompt.md`): required
  members; DM audience; `draft` status; positive issue numbers;
  `playerRevision` format (or `unavailable`); `source.revision` exactly equals
  `player:<playerIssueNumber>@<playerRevision>;transfer:<transferRevision>`;
  nullable/string-array fields; `decisionOwner` is `DM`; UTC `updatedAt`; and,
  in synthetic fixtures, no DM-only sentinel in the player-facing reply draft.

Generated Character Arc Weaver and DM-review output must use
`reviewStatus: "draft"`, as their prompts specify. The checked-in fictional
example files alone may use `"sample"` (the DM-review sample does). Explicit `SYNTHETIC_*_SENTINEL` strings are searched only in synthetic
fixture outputs. They are test markers, not real secrets, and this narrow
sentinel check is not a general confidentiality scanner.

These are static contract tests, not prompt execution. They cannot establish
factual fidelity, confidentiality, spoiler safety, prompt quality, whether an
AI obeys instructions, or whether the current prompts would generate the
stored sample outputs. In particular, checking a stored sample confirms
its shape and references only; it does not evaluate the prompts.

## Optional manual AI evaluation

Do not invoke a live model from CI or this suite. For any separately authorized
manual evaluation:

1. Freeze and record the exact standalone prompt file revision/hash, fixture
   input, expected-output rubric, and any relevant kit contract revision.
2. Obtain explicit budget approval **before** sending any live evaluation.
   Record the approved maximum spend and stop at that limit; otherwise do not
   run it. Do not send real campaign secrets or personal data.
3. Run each frozen input once with the approved provider/model and record
   provider, model/version, date, prompt/input revision, cost, and rubric
   findings. A human reviewer may add optional sanitized artifacts; do not
   record credentials, tokens, private campaign material, or unreviewed output.
4. Report observations and limitations. Do not let an evaluation alter prompts
   or fixtures automatically. Any improvement is a separate human-reviewed
   change. There are no self-improving loops, recurring evaluations, or
   unapproved resource use.
