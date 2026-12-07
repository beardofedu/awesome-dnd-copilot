# Prompt-regression fixtures

These JSON fixtures are fictional inputs and expected outcomes for the
deterministic prompt-contract runner.

- `accepted-*.json` files are examples expected to pass.
- `fail-*.json` files exercise specific invalid outputs and declare the
  expected error fragment. Some extend an accepted fixture with targeted
  changes.

## First steps

From the library root, run all fixtures and the stored kit examples:

```bash
python3 tools/prompt-regression/run.py
```

To inspect one accepted case, use
`python3 tools/prompt-regression/run.py --check-fixture accepted-party-journal.json`.
A deliberately failing fixture returns a nonzero result when checked alone.
See the [contract guide](../README.md); these checks do not execute prompts
or prove confidentiality.
