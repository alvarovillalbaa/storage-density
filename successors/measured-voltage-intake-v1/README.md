# Measured voltage intake v1

This isolated successor retains two complete author-released discharge CSVs
from DOI [10.21227/cm0f-jg66](https://doi.org/10.21227/cm0f-jg66), under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution and
measurement conditions are in [the intake report](../../docs/references/measured-voltage-intake-v1.md).
The archived source files remain byte-identical to the pinned creator repository.

Run from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=successors/measured-voltage-intake-v1/src python3.12 -m measured_voltage_intake_v1 successors/measured-voltage-intake-v1
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=successors/measured-voltage-intake-v1/src python3.12 -m unittest discover -s successors/measured-voltage-intake-v1/tests
```

The audit deliberately exits **1** with `status: evidence_limited`: the same
complete 3,764-pair voltage trace appears under both source-labeled cells and
crosses the proposed whole-cell partition. It is retained and blocks validation
readiness. Exit 0 means the supported intake checks pass; exit 2 means invalid
input/source integrity. No exit code establishes physical model validity.

No dependencies, network access or installation are required for replay.
The command is read-only and emits JSON on stdout. The
[retained audit](results/intake-audit.json) and
[independent duplicate comparison](results/cross-cell-duplicate-audit.json)
record the negative finding. This successor does not change the frozen pack
model or its study inputs.
