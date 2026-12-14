# Extra loaded voltage decline in GITT

The 10–60 s recovery windows supply 73 decisions at four residual
budgets where neither a shared square-root diffusion slope nor
arbitrarily large nonnegative earlier pulse amplitudes can account
for the measured pulse and rest together. This successor bounds the
rate of an extra voltage decline during the loaded window of each
decision. Both branch offsets remain free. The extra term is
constant within the rest window.
[Earlier history test](../gitt-history-v1/reference.md) ·
[Registered cohort](protocol.json)

Let Δt be the positive time interval of two active samples and ΔV their
chronological measured voltage change. Let D be their diffusion
coordinate difference. The earlier directional test supplies a
necessary negative slope interval with lower endpoint mL. With any
finite nonnegative earlier pulse amplitudes and any admitted clock,
the history term can only decrease D from its isolated value. The
latest possible current onset gives an upper bound Dmax on that
isolated difference. Hence mD ≥ mL Dmax. This implication holds even
when allowing large earlier pulse contributions that reverse the
active coordinate difference.

If the additional voltage decline has rate everywhere between zero
and ρ, its contribution to the measured pair is at least −ρΔt.
A maximum residual ε per sample requires

    ρ ≥ (mL Dmax − ΔV − 2ε) / Δt.

The largest such bound across the active sample pairs gives a
necessary rate for every admitted clock and history. For a constant
rate, multiplying by 20 s gives the added drop across the nominal
20-second loaded window. For a nonlinear decline the result bounds
the maximum rate and does not assert its window-integrated drop.

The finite candidates use the source sample-gap midpoints and either
zero earlier tails or each earlier tail with the current pulse's
relative amplitude. With coordinates fixed to directed intervals,
the pairwise residual constraints define a polygon in the common
slope and constant decline rate. Intersecting the active strips with
the rest slope interval gives a finite candidate and both offsets
whenever the inner polygon is nonempty. The independently parsed
audit checks the three supporting pairs for each lower bound and
the predicted voltage interval at every point of each witness.

A voltage trend compatible with a full-cell record cannot identify
which electrode or process produced it. Composition dependence of
equilibrium potential is one possible contribution. Interfacial,
finite-geometry, and other effects can also change pulse shape.
No new cell measurements, parameter calibration or physical
diffusion coefficient follow from this test.
[Prior analysis of GITT assumptions](https://doi.org/10.1149/1945-7111/ac3940)

Replay both artifacts with the external freeze digest published in
the [verification receipt](../../docs/results/2026/11-25/gitt-voltage-drift-verification.json).

```sh
python3 -B run.py replay --freeze-sha256 "$GITT_VOLTAGE_DRIFT_FREEZE_SHA256"
```
