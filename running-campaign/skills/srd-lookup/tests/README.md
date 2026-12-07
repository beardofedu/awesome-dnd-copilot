# SRD Lookup tests

[`test_srd_lookup.py`](test_srd_lookup.py) checks edition filters, lookups,
attribution, and error handling with mocked network responses. It does not
verify current Open5e availability or data.

## First steps

From the library root, run the offline standard-library tests:

```bash
python3 -m unittest discover -s running-campaign/skills/srd-lookup/tests -p 'test_*.py' -v
```

For an installed skill, use its `.github/skills/srd-lookup/tests` path. Read
the [skill guide](../README.md) before making a real third-party lookup.
