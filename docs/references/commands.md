# SDK and CLI examples

Last updated: 2026-11-03

Run from the repository root with Python 3.11+; the retained proof uses 3.12.
No installation or other project is needed for these commands:

```sh
PYTHONPATH=src python3.12 -m storage_density demo
PYTHONPATH=src python3.12 -m storage_density validate examples/design.json
PYTHONPATH=src python3.12 -m storage_density simulate examples/design.json examples/duty.json examples/state.json
PYTHONPATH=src python3.12 -m storage_density simulate examples/design.json examples/duty.json examples/state.json --csv examples/duty.csv
PYTHONPATH=src python3.12 -m storage_density size examples/requirements.json configs/catalog.json
PYTHONPATH=src python3.12 -m storage_density compare examples/comparison.json
```

Commands write JSON to stdout. Invalid files return exit status 2 with a reason
on stderr. A correctly executed infeasible simulation still returns its full
ledger with `status: infeasible`; inspect that field before using metrics.

`compare` accepts `protocol_id`, `reference_design_id`, `candidate_catalog` and
`scenarios`, as shown in `examples/comparison.json`. The research protocol in
`protocols/study.json` is a different record; `scripts/study.py` owns its
selection, sensitivity and replay workflow. Each sizing scenario has the shared
duty, initial state, mass/volume/service/retention constraints and explicit units
shown in `examples/requirements.json`.

CSV replaces the duty JSON's rows; the JSON retains origin, units, source,
sensitivity and service metadata. Headers are exactly
`start_s,duration_s,load_W,charge_W,ambient_C`. Times start at zero, use seconds,
and are contiguous constant-power intervals. Missing/nonfinite values fail.
The included CSV reproduces the JSON demonstration exactly.

The same inputs work with the pure API:

```python
from storage_density import simulate, size, compare
from storage_density.cli import load

trace = simulate(load("examples/design.json"), load("examples/duty.json"),
                 load("examples/state.json"))
selection = size(load("examples/requirements.json"), load("configs/catalog.json"))
comparison = compare(load("examples/comparison.json"))
```

Returned records retain source identities and canonical input digests. All
included records are hypothetical and require `sensitivity_study: true`.
