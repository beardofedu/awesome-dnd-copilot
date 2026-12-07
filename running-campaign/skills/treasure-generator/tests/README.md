# Treasure Generator tests

[`test_treasure_generator.py`](test_treasure_generator.py) checks seeded
results, weighted tables, dice, references, validation, and the fictional
example.

## First steps

From the library root, run the standard-library tests:

```bash
python3 -m unittest discover -s running-campaign/skills/treasure-generator/tests -p 'test_*.py' -v
```

For an installed skill, use its `.github/skills/treasure-generator/tests`
path. See the [skill guide](../README.md) for supplying your own tables and
seed.
