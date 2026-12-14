# Refined gain decisions for LiₓFePO₄ calorimetry

This retrospective calculation revisits the three unresolved gain values in the [bounded calibration comparison](../lfp-calorimetry-gain-v1.1/README.md). It retains the four fitted laws, the common 260 °C reference coefficients, the 300 °C isotherm, the composition domain and the gain and read-error model.

A trial tilt stays within the earlier certified bracket. Each coexistence contact is a stationary point in a strictly convex outer interval. After bisecting the derivative sign, evaluate the Gibbs energy difference at the midpoints of the two stationary brackets. Use the same polynomial coefficient for both phases by multiplying it by the difference of the two powers. Bound the displacement from each midpoint to its stationary point using the largest absolute tilted derivative at the bracket endpoints. The strict signs at the two tilt endpoints enclose the coexistence slope and both contacts. The enthalpy chord slope then follows from concavity over the enclosing contact span.

When the sign of the enthalpy derivative relative to its chord is fixed over each composition box, the extrema of the paired readout occur at composition corners. Evaluate each corner difference with one copy of the law's coefficients and one term for the chord slope. Other witness points retain the separate range bound. The inherited dyadic cover uses the tighter chord slopes and conservatively encloses each law when comparing different hypotheses. The independent audit checks the retained tangent endpoints with rational logarithm bounds and a convex tangent bound, checks the correlated heat witnesses and reads back the whole-domain rectangle covers. A technical diagnostic exercised the method on the same cases before sealing.

[Findings](../../docs/results/2026/12-04/lfp-calorimetry-gain-refinement-findings.md) ·
[Verification](../../docs/results/2026/12-04/lfp-calorimetry-gain-refinement-verification.json)
