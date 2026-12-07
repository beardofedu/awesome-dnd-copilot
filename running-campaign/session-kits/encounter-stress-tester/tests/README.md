# Encounter Stress Tester tests

[`test_encounter_stress_tester.py`](test_encounter_stress_tester.py) checks
input validation, arithmetic bounds, missing estimates, and the fictional
example output.

## First steps

From the library root, run the standard-library tests:

```bash
python3 -m unittest discover -s running-campaign/session-kits/encounter-stress-tester/tests -p 'test_*.py' -v
```

For an installed kit, use its `.github/session-kits/encounter-stress-tester/tests`
path. See the [kit guide](../README.md) for input requirements and the limits
of these estimates.
