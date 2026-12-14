# Current-conditioned voltage comparison and its evidence boundary

The circuit hierarchy follows the primary
[PyBaMM Thevenin description](https://docs.pybamm.org/en/v25.12.0/source/api/models/equivalent_circuit/thevenin.html):
an open-circuit element, an ohmic resistance and optional RC branches. Its
[RC implementation](https://docs.pybamm.org/en/v25.12.0/_modules/pybamm/models/submodels/equivalent_circuit_elements/rc_element.html)
provides the conventional first-order overpotential equation. PyBaMM is neither
installed nor executed here. The specific proxy, fitting and inference below
are this study's definitions; that documentation does not validate these cells.

## Matched voltage proxy

Use the source measured-current channel with discharge-positive `i=-I_measured`.
For each released discharge, incremental charge q starts at zero and follows
`q'=i/3600` in Ah. It is not SOC, and restarting this coordinate does not reset
physical cell SOH or assert an earlier charge/aging history. Both models receive
the same observed initial terminal voltage V0 and initial measured current i0.
Define a charge-dependent voltage trend `a1*q+a2*q^2`; it is not identified
absolute OCV or an electrochemical free-energy curve.

```
V_Rint = V0 + a1*q + a2*q^2 - R0*(i-i0)
V_1RC  = V0 + a1*q + a2*q^2 - R0*(i-i0) - Rp*z
tau*z' = i-z,  z(0)=0
```

R0 and Rp are constrained nonnegative, while the two empirical trend
coefficients are unconstrained. The initial RC state is an explicit assumption,
not a measured polarization state. No capacitance or material property is
inferred from the fitted time constant/resistance. Coefficients are effective
proxy parameters at these records and this interpolation, with no calibrated
parameter interval or identifiability claim.

Current is interpolated linearly between reported timestamps. For period dt,
g=`1-exp(-dt/tau)`, the endpoint state is

```
z1 = z0 + g*(i_start-z0) + (i_end-i_start)*(1-tau*g/dt).
```

The primary uses `expm1` for g. An independent Decimal80 route uses the
exponential linear-forcing solution with its own arithmetic. Nodal prediction
at sample j requires only current/time through j and the initial V0; no later
voltage, source Capacity, temperature, discharge endpoint or cycle index is a
feature. There is no voltage teacher forcing after V0. The complete known
current path makes this an offline current-conditioned reconstruction, not a
forecast of an unknown future load or a continuously verified device trajectory.

## Passive least squares and pre-evaluation selection

B0025 fits all released discharges. Initial anchored samples are excluded from
loss/metrics. Each record receives equal total weight, with each remaining
sample weighted by `1/(N_record-1)`. All original timestamps remain; no observed
voltage threshold selects or clips training/evaluation samples. This is a
sample-weighted diagnostic, not a time integral or count of independent trials.

For a fixed tau, features are q, q^2, -(i-i0), and optionally -z. The primary
normalizes feature columns and uses two-pass modified Gram–Schmidt QR. It
enumerates all active sets of the nonnegative resistances, retains feasible
solutions satisfying a fixed scaled-gradient guard and selects minimum loss.
The independent fit builds Decimal80 normal equations, uses pivoted elimination,
enumerates passive active sets and checks objective/parameter agreement. Shared
source traversal and the documented model remain trusted; neither is a formal
proof library or an independent full MATLAB reader.

Four tau values, 1/5/20/100 s, are fixed before fitting. The exposed B0026
selects the lowest macro mean squared voltage error, with an ascending-grid
tie rule within 1e-12 V2. The Rint baseline shares trend degree, fitting source,
weights, conditioning and constraints. The chosen model and all candidate fits
are written exclusively, then independently audited without opening B0027/B0028.
The evaluation action verifies external hashes of both prior artifacts before
writing its first claim and decoding either target cell. No target error enters
selection, normalization, coefficients or a second fit.

## Complete locally withheld evaluation

B0027/B0028 supply all their source discharges after coefficient sealing. Metrics
are per-record sample MSE/RMSE, maximum/mean voltage error and cell macro RMSE
from the mean record MSE. Relative improvement must reach 10% on each locally
withheld cell for the registered relative target. Separate authored diagnostics
are 0.050 V macro RMSE, 0.150 V maximum error and 1% maximum per-record terminal
energy error. They are exploratory thresholds without a use-case metrology or
physical qualification basis. Passing relative improvement does not override an
absolute failure, and passing voltage cannot validate temperature or life.

Source and predicted energy both integrate the product of their piecewise-linear
nodal voltage and current paths. This quantity is checked by independent Simpson
quadrature. It is not the exact continuous RC-model energy integral, nor an
established physical waveform integral across the retained sampling gaps. All
source samples and energy errors remain signed and untrimmed. A failed record
or cross-cell complete voltage/time duplicate is retained and denies clean local
evaluation admission; no replacement cell or favorable time window is selected.

The same source package and common experimental profile limit external transfer.
Cells/cycles are not independent population replicates; no p-value or confidence
interval is inferred. B0025/B0026 are exposed from intake, while B0027/B0028 are
locally withheld only until the phase gate. Public benchmark prior exposure and
independent physical cell identity are not established. Unknown sensor errors,
source processing, authentic earlier histories, coarse pulse sampling and
redistribution rights remain unresolved. No pack SDK, chemistry ranking,
thermal response, degradation law, service envelope or operating authority is
calibrated or validated by this comparison.
