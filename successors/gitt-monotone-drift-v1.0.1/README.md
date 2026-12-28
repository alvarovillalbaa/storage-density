# Nonincreasing loaded voltage in NMC811/graphite GITT

This exploratory study reuses the 73 pulse–rest decisions selected by
the earlier linear-drift study. The same midpoint clocks and histories
of relative amplitude zero and one isolate the effect of changing
the drift shape. A third arm permits one common prior-pulse amplitude
anywhere between zero and twice the target-pulse amplitude. For
midpoint exclusions in that arm, a separate pair test attempts to
exclude the full admitted clock box with independent amplitudes up to
the same cap.
[Protocol](protocol.json) ·
[Earlier linear model](../gitt-voltage-drift-v1/README.md)

Write each terminal voltage as an offset minus the current square-root
coordinate times a positive slope magnitude M, minus the summed history
coordinate times a nonnegative weight H, minus an extra decline. The
linear constraints on H/M express the history arm and preserve the one
diffusion slope shared with recovery. Only the active branch receives a
varying extra decline.

The corrected version uses the prior certified recovery strip for
the capped history family. Earlier pulses can increase the recovery
coordinate gap and allow a smaller slope magnitude. The initial
capture halted when the isolated strip rejected an existing finite
witness.

After moving the two diffusion terms to the measured side, each sample
gives an interval for the offset left after subtracting the decline.
For active times t, let L(t) and U(t) denote the lower and upper interval
limits. A nonincreasing offset path with peak slope magnitude R exists
exactly when every ordered pair satisfies

    L(s) − R max(t − s, 0) ≤ U(t).

Necessity follows from the two slope bounds. For sufficiency take the
maximum of the left side over all source times s, then connect the
resulting values linearly between samples. Recovery needs one constant
offset and so requires all intervals to share a point. Each pair gives
a half-plane in (M,H) for fixed R. Enclosing the roots produces a
conservative system for existence of a witness and a separate weaker
system for exclusion. A bounded bracket for the optimum R comes from
searching in steps of 0.5 µV/s. The reported product of R and 20 s
expresses a peak rate on a common voltage scale. The realized drop is
the difference of the two endpoints of the fitted decline.

The independent audit reparses the voltage rows and recalculates the
supporting roots. It proves selected weaker systems infeasible by
checking possible vertices and checks every fitted sample with finer
root enclosures. One-cell compatibility supports a model-shape
diagnosis. Inferring a physical diffusivity, an electrode-specific
mechanism or a validated battery design requires further measurements.
[Cell dataset](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Published discussion of GITT limitations](https://doi.org/10.1149/1945-7111/ac3940)

Replay with `run.py replay --freeze-sha256 HASH` using the freeze hash
recorded in the [verification receipt](../../docs/results/2026/11-25/gitt-monotone-drift-verification.json).
