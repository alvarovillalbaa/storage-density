# Locally withheld NASA voltage-model comparison

This successor compares a current-conditioned charge-trend/Rint model with a
matched model adding one passive RC branch. B0025 supplies fitting data and the
already exposed B0026 selects a time constant. B0027/B0028 are decoded only
after the fitted coefficients and independent fit audit are externally bound.
All four files were already present in the pinned source package. These are
locally withheld benchmark cells, with no claim of global prior non-exposure,
independent experimental batches or an untouched confirmatory population.

The [early design](design.json) precedes any fitting or target-cell decode.
The [protocol](protocol.json) and [source closure](source-contract.json) freeze
the complete study before numerical outcomes. The
[derivation](reference.md) defines current interpolation, incremental charge,
initial-voltage conditioning, passive fitting and separate error diagnostics.
The [original intake](../nasa-discharge-intake-v1.0.1/README.md) remains unchanged.

Run with an existing Python 3.11+ interpreter from this directory:

```sh
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py fit --freeze-sha256 FREEZE
python3 -B study.py fit-audit --freeze-sha256 FREEZE --fit-sha256 FIT
python3 -B study.py evaluate --freeze-sha256 FREEZE --fit-sha256 FIT --fit-audit-sha256 FIT_AUDIT
python3 -B study.py evaluation-audit --freeze-sha256 FREEZE --fit-sha256 FIT --fit-audit-sha256 FIT_AUDIT --evaluation-sha256 EVALUATION
```

Each first claim/result is exclusive. Every action also has a `-replay` suffix;
provide all parent hashes plus the expected output hash named for that result.
Replay compares complete bytes. A postseal correction requires a new version
and retention of first outcomes. [Development](development.json) uses distinct
artificial circuit/linear-algebra fixtures; [deviations](deviation.json) record
preseal choices without relabelling target exposure.

The first [fit](results/fit.json), [fit audit](results/fit-audit.json),
[evaluation](results/evaluation.json) and
[evaluation audit](results/evaluation-audit.json) are separate evidence phases.
An audit PASS concerns numerical/protocol checks. Relative improvement and
absolute diagnostics can fail independently. No threshold is tuned on target
errors and no target cell is swapped, truncated or used to refit parameters.

Only observed current/time and one initial voltage per discharge enter each
voltage path. Later voltages and source Capacity are not model inputs. Energy
is a product-integral of interpolated nodal predictions and recorded current;
between-sample physical waveform accuracy remains unresolved. Temperature,
degradation, absolute OCV/SOC, material parameters and operating authority are
not validated. Source rights, unknown sensor uncertainty, shared MAT traversal
and shared experiment provenance retain the earlier limitations. No new data
download, dependency, environment or change to the hypothetical pack SDK occurs.
