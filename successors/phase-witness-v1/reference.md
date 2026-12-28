# Constructive phase-instability witnesses

The [previous mixture stage](../reactive-mixture-v1/README.md) deliberately
withholds global phase claims. Selecting the lowest Gibbs root at a fixed
composition compares density branches while holding that composition fixed.
Different-composition daughter phases require another test.

The primary-author [Hua,Brennecke,Stadtherr manuscript](https://academicweb.nd.edu/~markst/zm97a.pdf),
April1997/revised October1997,was read as parsed PDF text on2026-11-17,especially
pages4-5 in zero-based PDF indexing. It distinguishes same-composition feed-root
selection from tangent-plane analysis and explains why ordinary searches do not
guarantee all minima. Screenshot requests returned reference entries without
viewable images here;no visual audit is claimed. The publisher page for
Michelsen1982 returned403;its full text was not read. This stage implements a
finite witness search,not the manuscript's interval-global-certification method.

At fixed T,P,remove terms common/linear in component amounts and define
`g_mix/(RT)=sum x_i ln(x_i)+g_res/(RT)`.
The standard-state chemical-potential terms cancel from any species-conserving
split. The common ln(P/P0) term also cancels because phase mole fractions sum
to one. No Shomate/liquid-reference offset is newly fitted or combined.

For a strictly positive reference composition z,select the mechanically stable
root with minimum molar G at z. Its dimensionless tangent chemical potentials
are `d_i=ln(z_i)+lnphi_i(z)`,up to the cancelled linear/common terms.
For any trial daughter y and mechanically stable root,
`TPD/(RT)=sum y_i ln(y_i)+g_res(y)/(RT)-sum y_i*d_i`,
using0ln0=0 at simplex boundaries. A negative TPD is a descent direction for
forming an infinitesimal daughter,but this implementation additionally evaluates
finite exact-feasible splits rather than relying only on that derivative.

For a one-mole feed,set beta_max=min z_i/y_i over positive y_i,then beta=f*beta_max
with registered0<f<1. Let r=(z-beta*y)/(1-beta). Exact Fraction arithmetic verifies
beta*y_i+(1-beta)*r_i=z_i for each species,plus positivity/normalization. The
finite Gibbs difference per RT per mole feed is
`Delta=beta*g_mix(y)/(RT)+(1-beta)*g_mix(r)/(RT)-g_mix(z)/(RT)`.
Every root used in a split has negative dp/dv;the complement uses its minimum-G
same-composition root. Delta below-1e-12,independently recomputed within1e-24,
is a constructive numerical counterexample to global stability of that model
reference. It does not identify the globally optimal phase compositions/fractions.

All physical PR roots Z>B are retained,including mechanically unstable roots.
The earlier Z>0.5 vapor filter is not reused. Primary root isolation/bisection
is in Z. The independent route uses the physical-volume polynomial
`P v³+(P b-RT)v²+(-3P b²-2RT b+a)v+(P b³+RT b²-a b)=0`,
derivative-extrema root isolation and safeguarded Newton within each interval.
Extensive residual Helmholtz derivatives provide its mu and P,while the
Legendre transform gives G. This reuses the frozen Helmholtz primitive while
avoiding the predecessor's largest-vapor-only volume solver.

The9 registered daughters are3 pure components,a barycenter and5 stoichiometric
recipe compositions. Exposed prior stationary references also include their own
exact composition as a daughter. No negative sampled witness is reported only
as NO_WITNESS_IN_REGISTERED_TRIAL_SET. Neither a finite grid nor failed finite
steps proves global stability. Positive witness counts are not required.

The new pressure anchors3/5MPa extend the authored computational domain in a
separate version. Prior<=1MPa source/captures remain untouched. Bulk recipe
labels freeze chemical species for phase screening;this is not a new reactive
equilibrium solution. Preserved63 stationary candidates are exposed input
compositions and are not rebranded independent confirmations. PR water/liquid
accuracy,interactions and phase kinetics remain unvalidated;no operating claim
or instruction for physical H2/O2 work follows.
