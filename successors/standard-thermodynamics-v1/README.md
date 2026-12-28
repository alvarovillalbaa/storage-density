# Standard thermodynamics v1

An offline producer of fixed standard-state H2/O2 water-formation thermodynamics.
Read the [model, primary sources and limits](../../docs/references/standard-thermodynamics-v1.md).
The immutable [receipt](receipt.json) supplies external byte hashes for four
decimal-string payloads. Consumers need no Python import from this repository.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=successors/standard-thermodynamics-v1/src python3.12 -m unittest discover -s successors/standard-thermodynamics-v1/tests
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/standard-thermodynamics-v1/scripts/study.py replay
```

This is thermodynamic reference accounting, not delivered device, pack, LH2-feed,
actual-air, mission or aircraft performance.
