# Library workflows

These are GitHub Actions workflows for maintaining this library, not templates
to install in a campaign. Their YAML files define their actual triggers,
permissions, and jobs.

| Workflow | Purpose |
|---|---|
| [`prompt-regression.yml`](prompt-regression.yml) | Runs deterministic contracts, customization lint, and resource tests |
| [`resource-catalog.yml`](resource-catalog.yml) | Checks catalog generation, assets, links, and search behavior |
| [`pages.yml`](pages.yml) | Builds and deploys the catalog on pushes to `main` or manual dispatch |
| [`knowledge-base.yml`](knowledge-base.yml) | Invokes knowledge-base synchronization on its configured events |
| [`knowledge-base-issue-artifact.yml`](knowledge-base-issue-artifact.yml) | Invokes the knowledge-base artifact workflow for newly opened issues |
| [`delete-merged-branch.yml`](delete-merged-branch.yml) | Deletes eligible same-repository head branches after PRs merge into the default branch |

## First steps

Read the target workflow before changing it, especially its event filters,
permissions, and reusable workflow or action references. Check the
[contribution guide](../../CONTRIBUTING.md) for local validation. Campaign
workflow templates have separate setup instructions in their own kit or
[importer guide](../../campaign-maintenance/actions/session-note-importers/README.md).
