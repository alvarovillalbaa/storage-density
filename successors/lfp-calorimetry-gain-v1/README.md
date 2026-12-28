# Common gain uncertainty in the LiₓFePO₄ calorimetry comparison

This retrospective design calculation uses the [four previously audited enthalpy laws and composition domain](../lfp-calorimetry-pair-v1/README.md) at 300 °C. Each indicated heat is modeled as `g H + b + e`, with the same unknown gain `g` and additive offset `b` for the two readings. The post-gain errors `e` are independent with halfwidth 1 J/mol. Taking a difference removes `b`. A gain halfwidth `γ` admits gains from `1−γ` to `1+γ`. Gains are allowed to differ across competing explanations because the gain is unobserved. Composition errors remain independent between samples and across explanations.

A witness encloses each thermodynamic difference and multiplies that interval by the gain interval. Two indicated differences are distinguishable if their pre-residual ranges are separated by strictly more than 4 J/mol. The whole composition domain is covered by dyadic rectangles. For each rectangle and law pair, form both signed differences between the indicated outputs. For each direction use the least upper bound obtained over admissible gain endpoints and corner shifts in the two compositions. The gain for each law is held fixed across that law's two predictions. Bernstein coefficients are combined before taking extrema, with chord-slope uncertainty added once per difference. The two orientations and zero bound the gap for each alternative. The least alternative gap bounds the four-law comparison.

The allowance for unknown gain can only shrink when its uncertainty interval grows. The frontier records the largest supported and smallest excluded halfwidths tested on the 0.005 grid. A fixed-pair witness is also evaluated on the same grid. An independent checker reconstructs the heat laws and verifies the witnesses and complete rectangle covers. A fixed-pair technical preflight preceded capture.

The assumed gain and residual errors define measurement requirements in this comparison. The calculation does not determine the repeatability or calibration of an instrument, validate the thermal preparation, or supply an observed heat difference for this pair.

[Findings](../../docs/results/2026/12-04/lfp-calorimetry-gain-findings.md) ·
[Verification](../../docs/results/2026/12-04/lfp-calorimetry-gain-verification.json)
