# Identified ranges for the GITT root-time voltage slope

The previous analysis retained one compatible slope for each history and
residual allowance. This exploratory follow-up projects the entire
feasible polytope onto the positive magnitude of that shared negative
slope, M in V/√s. It uses all 73 prior decisions and three history
families at the same midpoint clocks. [Parent model](../gitt-monotone-drift-v1.0.1/README.md) ·
[NMC811/graphite cell measurements](https://data.mendeley.com/datasets/98thdkgp8z/1)

For each family, one projection constrains the maximum decline rate to
the upper endpoint of its previously certified minimum-rate bracket.
A second removes that cap while keeping the decline nonincreasing.
The rate rows in the second projection each have a positive time
coefficient. For any point satisfying all other rows, the maximum finite
rate required by those rows constructs an admissible rate for that
point. The history weight H remains between the family's two multiples
of M in both projections.

Directed square-root bounds produce an inner and an outer polygon.
Clip each with the admitted pairwise voltage inequalities and minimize
and maximize M in the two polygons. The inner endpoint points have
actual admissible time-domain realizations, and the entire inner slope
interval is attainable by convexity. One or two nonnegative multipliers
on outer half-planes certify each outward endpoint. Their combined
normal has zero H component and M component ±1. The audit recalculates
the supporting rows and checks each endpoint's active reachability
intervals and rest-offset intersection at finer precision.

These are voltage-slope compatibility ranges from one full cell. The
limits of the sample clocks, history family, free offsets and residual
allowances remain part of the model. Different parts of the voltage
response can fit within those allowances. [GITT methods and limitations](https://doi.org/10.1149/1945-7111/ac3940) ·
[Protocol](protocol.json)

Replay `run.py replay --freeze-sha256 HASH` with the hash in the
[verification receipt](../../docs/results/2026/11-25/gitt-slope-range-verification.json).
