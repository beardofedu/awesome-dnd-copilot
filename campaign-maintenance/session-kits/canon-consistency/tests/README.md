# Canon Consistency tests

[`test_check_canon.py`](test_check_canon.py) checks manifest validation,
references, rules-edition labels, and command-line errors. The tests cover
structure, not whether campaign facts are true or narratively consistent.

## First steps

From the library root, run the standard-library tests:

```bash
python3 -m unittest discover -s campaign-maintenance/session-kits/canon-consistency/tests -p 'test_*.py' -v
```

For an installed kit, use its `.github/session-kits/canon-consistency/tests`
path instead. See the [kit guide](../README.md) for the manifest contract and
manual review process.
