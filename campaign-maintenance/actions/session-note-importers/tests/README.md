# Session-note importer tests

[`test_import_notes.py`](test_import_notes.py) exercises parsing, source
handling, and error cases with mocked providers. It does not test live
credentials or prove that a provider account has the needed permissions.

## First steps

From the library root, install the package's dependencies if they are not
already available, then run the tests:

```bash
python3 -m pip install -r campaign-maintenance/actions/session-note-importers/requirements.txt
python3 -m unittest discover -s campaign-maintenance/actions/session-note-importers/tests -p 'test_*.py' -v
```

Use the [importer guide](../README.md) for actual source setup and privacy
requirements. Do not put credentials in test fixtures.
