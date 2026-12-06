---
name: campaign-health-check
description: Run the campaign-health kit's metadata checker to report stale threads, overdue follow-ups, and missing links in a campaign manifest. Use when asked for a campaign health check or report. Requires the campaign-health session kit.
metadata:
  requires-kit: campaign-health
---

# Campaign health check

Runs the campaign-health kit's standard-library checker. It reads only the
explicit metadata in the manifest and never interprets campaign prose.

## Requirements

The campaign-health session kit must be installed at
`.github/session-kits/campaign-health/`, with a manifest the DM maintains
(usually `.github/session-kits/campaign-health/manifest.json`). If either is
missing, stop and say what's needed.

## Steps

1. Run from the campaign repository root:

   ```sh
   python3 .github/session-kits/campaign-health/check.py \
     --root . --manifest .github/session-kits/campaign-health/manifest.json \
     --output-dir .campaign-health-report
   ```

   Add `--today YYYY-MM-DD` only if the user gives a date.
2. Read `.campaign-health-report/summary.md` and `report.json`.
3. Summarize the findings by severity. Cite each finding's ID and manifest
   pointer. Don't treat a finding as proof that something in the story is
   wrong; the DM decides.
4. For a narrative read of the report, follow
   `.github/session-kits/campaign-health/interpretation.prompt.md`.
5. The report is DM-only. Don't commit it or share it with players unless the
   DM asks.
