# Oxygen reduction inversion v1

This exploratory successor asks what source-processing changes would reconcile
the two exposed nominal oxygen/water means with the six existing PR phase
composition boxes. It changes no physical model, interaction coefficient,
source observation or earlier first outcome. The
[derivation](reference.md) inverts the published reduction rather than fitting
the model or reconstructing unavailable experimental inputs.

The [protocol](protocol.json) fixes all six cases and five fugacity-factor
views before capture. The [source audit](source-audit.json) distinguishes the
visually read original method from a modern correlation rejected for its
smaller temperature/pressure domain. No new observation or independent
validation family is acquired. The inherited global phase-composition proofs
are reused by hash, not recomputed or relabelled as new confirmation.

The frozen processing numerator and estimated vapor fraction are exact
serialized parent values. They define a conditional numerical benchmark for
pure-gas fugacity and water pressure. Those scalars are not exact physical
properties or new enclosures of the original generalized chart. Exact rational
arithmetic propagates each inherited liquid-composition box through the inverse
formula. Required negative water pressure is retained, with a separate domain
classification; it is never clipped into an apparently feasible correction.

The first [study](results/study.json) and
[cross-multiplied audit](results/independent.json) record outcomes after the
[freeze](freeze.json). With an existing Python 3.11+ interpreter:

```sh
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3 -B -m unittest discover -s tests/unit
```

Run these from this successor directory. First claims use exclusive creation.
Replays verify externally supplied hashes and complete output bytes. Corrections
after seal require a successor version and retained first results. The
[development record](development.json) contains distinct analytic fixtures;
[deviations](deviation.json) distinguish preseal review from frozen results.

No measurement uncertainty, temperature-scale correction, pressure uncertainty,
confidence interval, empirical accuracy, storage/device performance or operating
authority follows. Exact arithmetic and model phase localization do not close
the missing experimental reduction or identify the cause of a disagreement.
Current source export and fresh installation remain Storage Guard gated.
