# Model limits at the two LiₓFePO₄ coexistence gaps

The symmetric regular solution and its cubic asymmetric extension
cannot produce the two coexistence gaps in the proposed LiₓFePO₄
phase diagram. Within a single homogeneous branch with ideal site
entropy, a fifth-degree excess polynomial is the lowest degree that
reproduces all four **nominal** contacts read at 260 °C. Across the
composition tolerances used for the figure, the quartic case remains
open. [Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

| Model with ideal site entropy | Result |
|---|---|
| Excess polynomial of degree at most three | Two disjoint gaps excluded for all coefficients |
| Quartic excess, nominal reading | Incompatible common-tangent constraints |
| Quartic excess, ±0.01 Li fraction per contact | 812 sub-boxes excluded and 14,760 outstanding at the search budget |
| Quartic excess, ±0.02 Li fraction per contact | 16,384 outstanding sub-boxes at the search budget |
| Quintic excess, nominal reading | Two global coexistence intervals, from 0.12 to 0.56 and from 0.66 to 0.85 |

Two equilibrium gaps with a stable band between them require
negative curvature in both gaps and positive curvature somewhere
between them. For the cubic model, the numerator of the curvature
has degree at most three and is positive at both composition
endpoints. It cannot change sign four times. This restriction
survives allowing the coefficients to vary with temperature.

At the four nominal compositions, the quartic model's two
common tangents would require the coefficient of `x²` to differ
by about 0.26505 in units of `g/(RT)`. The quintic construction
sets the four contact conditions exactly. Its curvature has the
four required sign changes and both chords lie on the global
convex envelope. The homogeneous solution is stable between
the chords. [Method](../../../../successors/lfp-gap-topology-v1/README.md)

The input is a manual reading of one isotherm of the authors'
proposed diagram. The authors report slow equilibration and
uncertainty in the phase boundaries. The ±0.01 and ±0.02 values
are reading sensitivities. The quintic coefficients interpolate
those four nominal readings at one temperature. Their physical
interpretation and transfer to other temperatures or particle
sizes remain unresolved.

The exact result replayed in a read-only, network-denied Gitless
stage with Python 3.11. An independent Python 3.12 audit used
Decimal logarithms and rational determinants to check the box
partition, the nominal incompatibility and the six curvature signs.
The first attempt retains the unproved boxes.
[Exact outcome](../../../../successors/lfp-gap-topology-v1/results/study.json)
· [Verification](lfp-gap-topology-verification.json)
