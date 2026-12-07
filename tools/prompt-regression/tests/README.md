# Prompt-regression tests

[`test_contracts.py`](test_contracts.py) checks fixture expectations,
schema and reference boundaries, and stored fictional kit examples.

## First steps

From the library root, run the standard-library tests and fixture runner:

```bash
python3 -m unittest discover -s tools/prompt-regression/tests -p 'test_*.py' -v
python3 tools/prompt-regression/run.py
```

See the [contract guide](../README.md) for the covered kits and limitations.
These are static checks, not live model evaluations.
