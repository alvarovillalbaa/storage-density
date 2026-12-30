# Working in storage-density

Last updated: 2026-11-02

Implement EN-02 only. Read README.md, docs/provenance/EN-02-storage-density.md
and docs/references/model.md before changing behavior. This is an offline
pack-accounting sensitivity SDK. Invented parameters are never measurements,
chemistry rankings, calibrated intervals, certification or hardware authority.

Preserve protocol freezes and first outcomes. A change after study outcomes
requires a new version and a recorded deviation. FND-01 owns portable evidence
envelopes. No cyclic imports, provider, database or live actuator is needed.

Run `PYTHONPATH=src python3.12 -m unittest discover -s tests/unit` and
`git diff --check`. Tests use T2 invented fixtures. Respect Storage Guard;
do not install environments or dependencies when it fails.

For frozen commands, follow the [replay guide](docs/runbooks/frozen-replay.md).
Preserve the [source-layout-v2 freeze](successors/source-layout-v2/freeze.json) and prior evidence.
