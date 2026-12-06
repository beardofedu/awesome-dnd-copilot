# Demo report: The Lanterns of Brackenmere

This is the output of a demo run of the Campaign Playtester on
[`examples/first-campaign`](../../../examples/first-campaign/README.md), the
library's fictional first-campaign walkthrough. That folder includes a short,
deliberately flawed draft of the campaign in
[`campaign/`](../../../examples/first-campaign/campaign/README.md).

How the demo was run:

- **Inputs:** `campaign_path: examples/first-campaign`, `rules_version: 5e 2024`,
  `personas: all`, at commit `536d67685631c3968d578931712d2ea6ed93686e`.
- **Scope:** the workflow's deterministic scope step accepted 6 Markdown files
  totaling 9,383 characters, well under the 60-file / 400,000-character cap.
- **Review:** the review ran through the chat prompt
  (`campaign-playtester.prompt.md` with `review-contract.md`).
- **Dedupe:** a search of this repository's open `playtest` issues found no
  matching fingerprints.
- **Filing:** the run stopped at the Phase 1 drafts, because the DM did not
  reply **file issues**. Nothing was filed in this public library repository.
  The same drafts were later filed, unchanged except for issue numbers, in
  [awesome-dnd-campaign-playtest-example](https://github.com/beardofedu/awesome-dnd-campaign-playtest-example): parent report
  [#1](https://github.com/beardofedu/awesome-dnd-campaign-playtest-example/issues/1) with sub-issues #2–#11.

Images of each draft, rendered as they would appear on GitHub, are in
[`examples/first-campaign/campaign/playtest-issues/`](../../../examples/first-campaign/campaign/README.md#playtest-issue-images).

The drafts below show the parent issue and its ten sub-issues, rendered from
the templates in [`review-contract.md`](review-contract.md). Issue numbers
(#100–#110) are placeholders for the numbers GitHub assigns at filing. In the
example repository, #100 is #1 and #101–#110 are #2–#11.

---

## Parent issue

**Title:** `[playtest] The Lanterns of Brackenmere @ 536d676`
**Labels:** `playtest`, `playtest:report`

```markdown
<!-- playtest-report: examples/first-campaign@536d67685631c3968d578931712d2ea6ed93686e -->
## Campaign playtest report

**Campaign:** `examples/first-campaign` at `536d67685631c3968d578931712d2ea6ed93686e`
**Rules version:** 5e 2024 (stated in campaign-overview.md:12)
**Personas run:** optimizer, chaos, cautious, wanderer, unlucky
**Verdict:** Review complete

> Simulated playthroughs, not live playtesting. DM-only spoilers below.

### Findings

| ID | Severity | Category | Finding | Issue |
|---|---|---|---|---|
| PT-01 | Blocker | Clue chain | Maud refuses parties who arrive with the reeve, but the hook brings them with him | #101 |
| PT-02 | Blocker | Endgame | Refusing or angering the Reed Queen ends the campaign | #102 |
| PT-03 | Major | NPC dependency | Sister Maud is the only source of the token and the rite, and she can flee forever | #103 |
| PT-04 | Major | Clue chain | A single DC 18 check at level 1 is the only clue to the Reed Court | #104 |
| PT-05 | Major | Progression | The finale assumes level 5, but milestones reach level 3 | #105 |
| PT-06 | Major | Continuity | The Feast is one month away in the overview but three days away in Arc 2 | #106 |
| PT-07 | Major | Hooks and motivation | The opening hook offers only a 10 gp fee and no other reason to stay | #107 |
| PT-08 | Minor | Continuity | The Lamplighter is named "Harl Venn" in Arc 2 but "Harrow Venn" elsewhere | #108 |
| PT-09 | Minor | Loose threads | The drowned bell is foreshadowed but never pays off | #109 |
| PT-10 | Question | Player agency | No outcome is defined if the party accepts Harrow's tithe offer | #110 |

### Persona playthroughs

**Optimizer.** Assumes the party takes the reeve's job (arc-1:5-7) and skips
optional scenes. Reaches Maud (arc-1:18-20). Because the party arrived with the
reeve, Maud refuses to speak to them (PT-01). If the party works around that,
it reaches level 2 (arc-1:32-33) and level 3 (arc-2:28). It then arrives at a
finale tuned for level 5 (finale:5) (PT-05). It plans around the one-month
deadline (overview:26-27) but finds the Feast starting in three days
(arc-2:5) (PT-06).

**Chaos Agent.** Threatens Maud when she refuses (arc-1:22). She flees for
good, so the token and the rite are lost (PT-03). Insults the Reed Queen
(arc-2:12-14), which ends the campaign (arc-2:28-29) (PT-02). In a variant
run, the party accepts Harrow's tithe (finale:10-11). No outcome is defined
(PT-10).

**Cautious Party.** Investigates the lantern thoroughly but still needs one
DC 18 roll (arc-1:12-13) (PT-04). Distrusts the fey bargain and declines it.
The campaign ends (PT-02). Long rests use up time the party believes it has,
because of the timeline contradiction (PT-06).

**Wanderer.** Declines the reeve's 10 gp. The campaign offers no other reason
to stay (arc-1:6-7) (PT-07). If the party returns later and refuses the
Queen's errand, the finale is unreachable (PT-02).

**Unlucky Table.** Fails the DC 18 check, so the sigil is never found
(arc-1:12-14) (PT-04). Maud still names the Court, but only if she will speak
to the party (PT-01). Misses the bell warning entirely. The bell never matters
anyway (PT-09).

### Coverage

- Clue chain: Issue found (PT-01, PT-04)
- NPC dependency: Issue found (PT-03)
- Player agency: Issue found (PT-10)
- Hooks and motivation: Issue found (PT-07)
- Continuity: Issue found (PT-06, PT-08)
- Progression: Issue found (PT-05)
- Pacing: No supported issue found beyond the timeline contradiction in PT-06
- Rules support: No supported issue found (5e 2024 is stated)
- Loose threads: Issue found (PT-09)
- Endgame reachability: Issue found (PT-02)
- Tone consistency: No supported issue found

### Already tracked

None.

### Not filed (over limit)

None.

### Files reviewed

- `examples/first-campaign/README.md` (4,518 characters): setup walkthrough, no playable content
- `examples/first-campaign/campaign/README.md` (753 characters): file index, no playable content
- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md` (1,278 characters)
- `examples/first-campaign/campaign/arc-2-the-reed-court.md` (897 characters)
- `examples/first-campaign/campaign/campaign-overview.md` (1,271 characters)
- `examples/first-campaign/campaign/finale-the-last-lantern.md` (666 characters)

### Limitations

Persona runs are thought experiments, not exhaustive or empirical play. Nothing
in the campaign was edited, and no existing issue was modified.
```

---

## Sub-issues

Each sub-issue is linked to #100 as a GitHub sub-issue.

### #101 — `[playtest] PT-01: Maud refuses parties who arrive with the reeve, but the hook brings them with him`

**Labels:** `playtest`, `playtest:finding`, `playtest:clue-chain`, `severity:blocker`

```markdown
<!-- playtest-fingerprint: clue-chain:examples/first-campaign/campaign/arc-1-the-drowned-lights.md:scene-2-sister-mauds-shrine -->
**Severity:** Blocker · **Confidence:** Medium · **Category:** Clue chain
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:5-7` — "Reeve Harrow Venn meets the party at the causeway gate… The adventure assumes the party accepts"
- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:18-20` — "gives them a reed token… She will not speak to anyone who arrived with the reeve."
- `examples/first-campaign/campaign/arc-2-the-reed-court.md:6-8` — "Only a visitor holding Sister Maud's reed token may enter… no other way in."
- `examples/first-campaign/campaign/finale-the-last-lantern.md:15-17` — "requires the rite Sister Maud teaches in Arc 1… There is no other method."

### Triggered by

All personas. The only hook brings the party in with the reeve, and Maud is
the only source of the token and the rite.

### What happens

The hook has the reeve meet and hire the party, and Maud refuses anyone who
arrived with him. If the DM reads "arrived with the reeve" to include the
hired party, the party cannot get the token (so Arc 2 is closed) or the rite
(so the finale cannot be won).

### Potential solutions

1. **Narrow Maud's refusal** — she distrusts the reeve but helps after a test of sincerity or a favor. *Trade-off:* keeps her suspicion, but makes it a hurdle rather than a wall.
2. **Add a second entry point** — the party can also meet Maud before the reeve, for example through Old Tamsin's ferry. *Trade-off:* adds a scene, but also strengthens the hook (PT-07).
3. **Make her refusal a clue** — her hostility toward the reeve becomes the first hint that he is the Lamplighter, and she relents once the party notices. *Trade-off:* reveals the villain earlier.

### Assumptions and questions

- Is "arrived with the reeve" meant to include a party the reeve hired at the gate?

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #102 — `[playtest] PT-02: Refusing or angering the Reed Queen ends the campaign`

**Labels:** `playtest`, `playtest:finding`, `playtest:endgame`, `severity:blocker`

```markdown
<!-- playtest-fingerprint: endgame:examples/first-campaign/campaign/arc-2-the-reed-court.md:arc-conclusion -->
**Severity:** Blocker · **Confidence:** High · **Category:** Endgame reachability
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-2-the-reed-court.md:28-29` — "If the party refused the bargain or angered the Queen, the campaign cannot continue to the finale."
- `examples/first-campaign/campaign/finale-the-last-lantern.md:5-6` — "Without the knights, the mill's fey wards cannot be crossed."

### Triggered by

Chaos Agent (angers the Queen), Cautious Party (declines a fey bargain), and
Wanderer (ignores the errand).

### What happens

Refusing a fey bargain is a natural choice, but it ends the campaign. The
finale also needs the Queen's knights to cross the wards, so there is no
fallback route.

### Potential solutions

1. **Add a costly alternative** — the party can break the wards with Maud's rite or a sacrifice, at a lasting price. *Trade-off:* needs a new mechanic, but keeps refusal meaningful.
2. **Let the Queen's terms change** — after refusal she offers a harsher bargain later, or a rival courtier offers help. *Trade-off:* adds an NPC or scene.
3. **Make the knights optional** — the knights make the finale easier; the wards slow the party instead of stopping it. *Trade-off:* reduces the Queen's leverage.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #103 — `[playtest] PT-03: Sister Maud is the only source of the token and the rite, and she can flee forever`

**Labels:** `playtest`, `playtest:finding`, `playtest:npc-dependency`, `severity:major`

```markdown
<!-- playtest-fingerprint: npc-dependency:examples/first-campaign/campaign/finale-the-last-lantern.md:relighting-the-lantern -->
**Severity:** Major · **Confidence:** High · **Category:** NPC dependency
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:22` — "If the party threatens Maud, she flees into the fen and is not seen again."
- `examples/first-campaign/campaign/finale-the-last-lantern.md:15-17` — "requires the rite Sister Maud teaches in Arc 1… There is no other method."

### Triggered by

Chaos Agent, who threatens Maud in Scene 2.

### What happens

Maud provides both the reed token and the rite. If she flees, Arc 2 is closed
and the finale cannot be won. Arc 1 also says she "explains the lantern
rites" but never says she teaches the rite (arc-1:18).

### Potential solutions

1. **Record the rite elsewhere** — copy it in the shrine's records or in Old Tamsin's memory. *Trade-off:* Maud matters less.
2. **Let her return** — she resurfaces later, frightened but willing, if the party makes amends. *Trade-off:* softens the consequence of threatening her.
3. **Make the teaching explicit** — have Arc 1 state when and how she teaches the rite, and what happens if she does not. *Trade-off:* clarifies the scene without adding a backup.

### Assumptions and questions

- Is Maud meant to teach the rite in Scene 2, or only explain it?

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #104 — `[playtest] PT-04: A single DC 18 check at level 1 is the only clue to the Reed Court`

**Labels:** `playtest`, `playtest:finding`, `playtest:clue-chain`, `severity:major`

```markdown
<!-- playtest-fingerprint: clue-chain:examples/first-campaign/campaign/arc-1-the-drowned-lights.md:scene-1-the-dark-lantern -->
**Severity:** Major · **Confidence:** High · **Category:** Clue chain
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:12-14` — "DC 18 Intelligence (Investigation) check… The sigil is the only clue that points to the Reed Court."

### Triggered by

Unlucky Table, which fails the check, and Cautious Party, which searches
thoroughly but still needs the roll.

### What happens

A high DC at level 1 is often failed. Without the sigil, the party has nothing
to bring to Maud, and the arc conclusion requires the sigil (arc-1:32).

### Potential solutions

1. **Add more clues** — reed-court footprints, a fey glamour on the water, or a witness who saw the gates open. *Trade-off:* the sigil feels less special.
2. **Fail forward** — failing the check still finds the sigil, but costs time or draws the drowned dead. *Trade-off:* the check now decides cost, not access.
3. **Lower the DC or let thorough searching find it automatically** — *Trade-off:* removes tension from the scene.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #105 — `[playtest] PT-05: The finale assumes level 5, but milestones reach level 3`

**Labels:** `playtest`, `playtest:finding`, `playtest:progression`, `severity:major`

```markdown
<!-- playtest-fingerprint: progression:examples/first-campaign/campaign/finale-the-last-lantern.md:arrival -->
**Severity:** Major · **Confidence:** High · **Category:** Progression
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/campaign-overview.md:15` — "milestone, one level at the end of each arc."
- `examples/first-campaign/campaign/campaign-overview.md:20-22` — "(levels 1–2)… (levels 2–3)… (level 5)"
- `examples/first-campaign/campaign/arc-2-the-reed-court.md:28` — "The party reaches level 3."
- `examples/first-campaign/campaign/finale-the-last-lantern.md:5` — "arrives at the old mill at level 5"

### Triggered by

Optimizer, who tracks advancement against the stated plan.

### What happens

Two milestones take the party from level 1 to level 3, but the finale is
written for level 5. The finale's encounters may be tuned for characters two
levels higher than the party.

### Potential solutions

1. **Add an arc or milestones** — add a short arc or two extra milestones before the finale. *Trade-off:* adds sessions.
2. **Rescale the finale for level 3** — adjust the Lamplighter encounter and the number of drowned dead. *Trade-off:* the finale may feel smaller.
3. **Grant a story-based level jump** — for example, the Queen's blessing. *Trade-off:* players may feel it is unearned.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #106 — `[playtest] PT-06: The Feast is one month away in the overview but three days away in Arc 2`

**Labels:** `playtest`, `playtest:finding`, `playtest:continuity`, `severity:major`

```markdown
<!-- playtest-fingerprint: continuity:examples/first-campaign/campaign/arc-2-the-reed-court.md:entering-the-court -->
**Severity:** Major · **Confidence:** High · **Category:** Continuity
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/campaign-overview.md:26-27` — "The Feast of Reeds falls one month after the first lantern drowns."
- `examples/first-campaign/campaign/arc-2-the-reed-court.md:5-6` — "Three days after the first lantern drowned, the Feast of Reeds begins"

### Triggered by

Optimizer and Cautious Party, who plan rests and side trips around the stated
deadline.

### What happens

A party that plans around a month-long deadline finds the Feast, and the only
way into the Court, opening within three days. The time pressure the campaign
promises in its premise (overview:7-8) has no in-world signals.

### Potential solutions

1. **Pick one timeline** — choose a single date and add countdown signals, such as lanterns drowning on a schedule. *Trade-off:* a short timeline limits side content.
2. **Separate the two events** — the Court opens early for a preliminary feast, and the main Feast stays a month away. *Trade-off:* adds a new detail to track.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #107 — `[playtest] PT-07: The opening hook offers only a 10 gp fee and no other reason to stay`

**Labels:** `playtest`, `playtest:finding`, `playtest:hook`, `severity:major`

```markdown
<!-- playtest-fingerprint: hook:examples/first-campaign/campaign/arc-1-the-drowned-lights.md:hook -->
**Severity:** Major · **Confidence:** High · **Category:** Hooks and motivation
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:5-7` — "offers 10 gp each… The adventure assumes the party accepts; there is no other reason for them to be in Brackenmere."

### Triggered by

Wanderer, who declines the job.

### What happens

If the party turns down the reeve, the campaign has no other way to draw them
in. The only hook also comes from the secret villain, which ties into PT-01.

### Potential solutions

1. **Add personal hooks** — a relative lost on the causeway, or a debt owed to the shrine. *Trade-off:* needs session-zero input from players.
2. **Let the threat find the party** — the drowned dead attack the party's camp the first night. *Trade-off:* the opening becomes more reactive.
3. **Offer a second patron** — Maud or Old Tamsin asks for help directly. *Trade-off:* reduces the reeve's early role.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #108 — `[playtest] PT-08: The Lamplighter is named "Harl Venn" in Arc 2 but "Harrow Venn" elsewhere`

**Labels:** `playtest`, `playtest:finding`, `playtest:continuity`, `severity:minor`

```markdown
<!-- playtest-fingerprint: continuity:examples/first-campaign/campaign/arc-2-the-reed-court.md:revelation -->
**Severity:** Minor · **Confidence:** Medium · **Category:** Continuity
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/campaign-overview.md:32` — "Harrow Venn, reeve of Brackenmere; secretly the Lamplighter."
- `examples/first-campaign/campaign/arc-2-the-reed-court.md:23` — "The Reed Queen names Harl Venn as the Lamplighter."

### Triggered by

The cross-file continuity check (no single persona).

### What happens

The key revelation names someone the players have never met. Players may
think "Harl" is a relative or a different person, which blurs the reveal.

### Potential solutions

1. **Fix the typo** — use "Harrow" throughout. *Trade-off:* none.
2. **Make it intentional** — "Harl" is his fey true name, and a later clue connects the two names. *Trade-off:* adds a puzzle that needs its own clues.

### Assumptions and questions

- Is "Harl" a typo or an intentional alias?

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #109 — `[playtest] PT-09: The drowned bell is foreshadowed but never pays off`

**Labels:** `playtest`, `playtest:finding`, `playtest:loose-thread`, `severity:minor`

```markdown
<!-- playtest-fingerprint: loose-thread:examples/first-campaign/campaign/arc-1-the-drowned-lights.md:scene-3-night-on-the-causeway -->
**Severity:** Minor · **Confidence:** High · **Category:** Loose threads
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/arc-1-the-drowned-lights.md:27-28` — "Mind the drowned bell. When it rings, the last lantern is already lost."
- `examples/first-campaign/campaign/campaign-overview.md:34` — "Old Tamsin, ferrywoman who hears the drowned bell under the water."

### Triggered by

All personas reach the warning. No file mentions the bell after Arc 1.

### What happens

The bell is set up as a doom signal, but it never rings or matters. Players
who track it will expect a payoff.

### Potential solutions

1. **Use it as the finale's countdown** — the bell starts ringing in the finale as a timer. *Trade-off:* adds a mechanic to the finale.
2. **Use it as a fail state** — if the bell rings before the party arrives, the epilogue changes. *Trade-off:* needs an alternate ending.
3. **Cut the warning** — *Trade-off:* loses atmosphere.

### Assumptions and questions

None.

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```

### #110 — `[playtest] PT-10: No outcome is defined if the party accepts Harrow's tithe offer`

**Labels:** `playtest`, `playtest:finding`, `playtest:agency`, `severity:question`

```markdown
<!-- playtest-fingerprint: agency:examples/first-campaign/campaign/finale-the-last-lantern.md:the-lamplighter -->
**Severity:** Question · **Confidence:** Medium · **Category:** Player agency
**Part of:** #100

### Evidence

- `examples/first-campaign/campaign/finale-the-last-lantern.md:10-11` — "He offers the party a share of the fen's tithe if they let the lantern drown."
- `examples/first-campaign/campaign/finale-the-last-lantern.md:21-22` — "If the lantern is relit…" (the only outcome defined)

### Triggered by

Chaos Agent, who accepts villain offers.

### What happens

The villain makes an offer that a party can accept, but only the relit outcome
is described. This may be intentional, with the DM improvising, or it may be
a gap.

### Potential solutions

1. **Write a short "dark ending"** — describe what happens if the lantern drowns. *Trade-off:* extra writing for a rarely chosen path.
2. **Make the offer a trap** — accepting it betrays the party, which leads back to the fight. *Trade-off:* the choice is less real.
3. **Leave it to the DM** — add a note that the outcome is for the DM to improvise. *Trade-off:* no support for the DM at the table.

### Assumptions and questions

- Is a "villain wins" ending in scope for this campaign's hopeful tone (overview:14)?

### DM decision

- [ ] Accept and choose an option
- [ ] Won't fix (intentional design)
- [ ] Needs more context
```
