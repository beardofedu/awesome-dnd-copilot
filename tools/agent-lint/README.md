# Agent lint

`check_agents.py` checks this repository's Copilot customization files for
mistakes that GitHub Copilot would otherwise ignore silently. It uses only the
Python standard library.

```sh
python3 tools/agent-lint/check_agents.py
python3 -m unittest discover -s tools/agent-lint -p 'test_*.py' -v
```

## What it checks

**Custom agents** (`<phase>/agents/*.md`, excluding the folder's `README.md`):

- YAML front matter is present, with non-empty `name` and `description`.
- `tools` is a list. Each entry is a built-in alias (`execute`, `read`, `edit`,
  `search`, `agent`, `web`, `todo`), `*`, or an MCP tool in `server/tool` or
  `server/*` form. Copilot ignores unknown names, so a bare `github` would
  quietly grant nothing.
- `tools: []` turns off every tool. It's allowed only with a trailing comment
  that says why, for example `tools: []  # Works only from supplied text`.
- Front-matter keys are ones Copilot recognizes, and boolean settings are
  `true` or `false`.
- Every `handoffs` entry has a `label` and an `agent` that matches another
  agent's `name` (or a built-in agent such as `agent`).
- Agent names are unique.
- The body has a `# Title` heading and is at most 30,000 characters.

**Prompt files** (`<phase>/prompts/*.prompt.md`): a `description` is present,
tools are valid, `agent` names a built-in agent or one of this
repository's agents, and every `${...}` variable is one VS Code supports, such as
`${input:name}` or `${selection}`.

**Agent Skills** (`<phase>/skills/*/SKILL.md`): `name` matches the directory
name and uses lowercase words joined by hyphens, and `description` is present
and at most 1,024 characters.

The front-matter reader supports the YAML shapes used in this repository:
scalars, inline and block lists, and lists of mappings. Keep front matter in
those shapes.
