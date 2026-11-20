# storage-density

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Energy
<!-- project-family:end -->

Last updated: 2026-11-04

EN-02: an offline battery pack accounting, simulation and constrained sizing
SDK. Python 3.11+; domain execution uses only the standard library.

Development delivery is integrated in [PR #1](https://github.com/alvarovillalbaa/storage-density/pull/1).
[Release status](docs/release-status.json) records verification and remaining
scientific evidence requirements.

```sh
PYTHONPATH=src python3.12 -m storage_density demo
PYTHONPATH=src python3.12 -m storage_density --help
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
```

Read the [source specification](docs/sources/EN-02-storage-density.md),
[model and boundary](docs/references/model.md),
[acceptance map](docs/references/acceptance.md) and [thesis](reports/thesis.md).
The source permits a pack-accounting sensitivity release when available data
cannot support comparative chemistry claims. All included pack parameters and
duty cycles are invented. No empirical, lifetime, chemistry-superiority or
safe-operation claim follows from these results.

The public API is `simulate(design, duty_cycle, initial_state)`,
`size(requirements, candidate_catalog)` and `compare(protocol)`. JSON records
carry explicit units and immutable input hashes. The CLI also accepts CSV duty
cycles; see [SDK and CLI examples](docs/references/commands.md) or run `--help`.
No other research repository
is needed for the demonstration. FND-01 validation is a separate offline check
using its already available validator. Source export replay is not installation.

Reproduce the complete retained study with:

```sh
PYTHONPATH=src:. python3.12 scripts/study.py replay
```

The study retains eight pilot and 816 main attempts. The final accounting and
verification corrections preserve every numerical outcome; see the thesis for
deviations and proof limits. Exported envelopes are under `results/contracts/`.
The SDK supports hypothetical inputs only; measured chemistry calibration and
physical operating qualification require a separate evidence-backed release.

No redistribution license is assigned to original code in this personal release.
