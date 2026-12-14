# Common composition bias in differential LiₓFePO₄ calorimetry

How does the calibration tolerance change when part of the lithium-fraction
error is shared between the two preparations? Use the four frozen 300 °C
enthalpy laws and the 720 pair designs from the verified three-read study.
The [protocol](protocol.json) fixes the total composition halfwidth,
the allocations to common and independent errors, and the per-read heat error.

For nominal compositions `x < y`, the true compositions are
`x + s + e_x` and `y + s + e_y`. The two independent residuals have
equal bounds. Their halfwidth plus the common shift halfwidth is 0.00145.
Each hypothetical law can explain the same readout with its own allowed
realizations of these errors and the instrument gain. The additive
instrument offset cancels within each differential measurement.

The centered enthalpy is strictly concave over the admitted compositions
for every law. The compositions remain ordered throughout the error box,
so the differential heat decreases with the common shift for every fixed
pair of independent errors. Its extreme values thus use the two common
endpoints. At each endpoint, the independent errors vary over a rectangle.
The heat minimum over each composition interval is attained at an endpoint.
Concavity also allows an interior maximum. Enclose that maximum and propagate
both inner and outer intervals of attainable differential heat.

The two positive-gain envelopes and two differential heat-error intervals
overlap whenever the indicated ranges are separated by at most 4 J/mol.
Find the supremum of gain halfwidths allowing strict separation from all
three quintics and bracket the best design on the inherited grid. The lower
bound has one explicit pair while the upper bound applies to all listed
pairs. The fitted laws, gain and composition error allocations describe a
conditional design study at one temperature. The experiment would require
independently calibrated composition and heat errors.

[Findings](../../docs/results/2026/12-04/lfp-calorimetry-composition-bias-findings.md) ·
[Verification](../../docs/results/2026/12-04/lfp-calorimetry-composition-bias-verification.json)
