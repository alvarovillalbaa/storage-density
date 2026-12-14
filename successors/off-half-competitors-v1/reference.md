# Inventory-preserving competitors in the closed gradient model

Use the unchanged [functional](../finite-gradient-v1/reference.md), f(c)=
c ln c+(1-c)ln(1-c)+w c(1-c), gradient coefficient b/(2pi²), with fixed mean m.
All parameters and energies are dimensionless. The complete exposed cohort has
1470states. We reuse the1072 global-uniform certificates from the accepted
[entropy support](../off-half-support-v1/audit-correction-v1.0.1/README.md).
The other398 source labels describe failure of that sufficient test. They do
not override the separate information already supplied by the local spectrum.

Choose endpoints l<h=1-l. A left plateau at l, one linear ramp to h of width
tau, and a right plateau at h form a continuous H1 field on the unit interval.
Let d=h-l and p=(m-l)/d. The plateau lengths must be

    L=1-p-tau/2, R=p-tau/2, 0<tau<=tau_max=2min(p,1-p).

Then L+tau+R=1 and L*l+tau*(l+h)/2+R*h=m exactly. The whole field stays in
[l,h], with finite gradient energy G/tau where G=b*d²/(2pi²). Endpoints are
free in this static variational problem. At a zero-length plateau the endpoint
slope need not vanish; natural Neumann conditions characterize stationary
solutions, not all admissible H1 competitors. Ramp corners have derivative
jumps but finite H1 energy. No chemical-potential/no-flux trajectory is claimed.

Symmetry gives f(l)=f(h). With C=f(l)-f(m) and
A=integral_l^h f(c)dc/d-f(l), the exact energy difference is

    DeltaE(tau)=C+A*tau+G/tau.

The primary integrates the logarithmic potential using
P(c)=c²ln(c)/2-c²/4-(1-c)²ln(1-c)/2+(1-c)²/4+w(c²/2-c³/3).
The audit uses the separate identity

    A=l*h/d * ln(h/l)-1/2+w*d²/6.

That identity follows by integration by parts and symmetry, independently of
the primary primitive evaluation. For fixed positive G, minimization over the
entire admissible width interval is elementary: if A<=0 or G>=A*tau_max²,
the minimum is at tau_max; otherwise it is C+2sqrt(A*G). A lower calculation
uses lower endpoints C_lo,A_lo,G_lo and an exact rational square-root enclosure.
An upper calculation evaluates C_hi+A_hi*tau+G_hi/tau at a strictly positive
rational admissible width. It is therefore an actual-profile upper bound.
Correlations discarded by these coefficient intervals only widen the enclosure.
An interval width below1e-16 checks numerical precision, not physical error.

Every one of eight frozen endpoint pairs is retained for every source state:
11760slots, including incompatible inventories. A negative family upper value
supplies a lower-energy field. A nonnegative family lower value excludes only
that endpoint-pair/plateau/ramp family; it cannot certify the all-field uniform
minimum. Selection of the best witness is over these fixed endpoint pairs and
continuous widths, not over all H1 fields or all possible endpoints.

## Local curvature and explicit small perturbations

The uniform state's first fixed-inventory Hessian factor is
H1=1/[m(1-m)]-2w+b. If H1<0, choose c=m+a*cos(pi*s), with
0<a<=min(m,1-m)/2. Third-order Taylor expansion, odd cosine cancellation and
positive fourth entropy derivative give

    H1*a²/4 <= DeltaE <= H1*a²/4+M4*a⁴/64,
    M4=2/(m-a)^3+2/(1-m-a)^3.

The factors use integral cos²=1/2 and integral cos⁴=3/8; the gradient term is
b*a²/4. M4 bounds the fourth derivative over the entire composition range.
Repeated dyadic reduction must eventually give a negative upper bound for
H1<0. The protocol caps reductions and verifies every selected witness. These
288 growing source cases are thereby explicitly excluded from uniform local
and global minimality, rather than left under the old sufficient-test label.

If H1>0, continuity of f'' supplies a composition neighborhood with
f''>=f''(m)-H1/2. Taylor and Poincare then give DeltaE>=H1/4*integral(c-m)²>0
for every nonconstant field in that neighborhood. The one-dimensional H1
embedding makes this a strict local minimum in the H1 topology. Combining that
fact with an admitted lower-energy ramp certifies a uniform strict local but
non-global minimum. This is variational metastability only in the written model;
no barrier, escape time, hysteresis, nonlinear attraction or physical specimen
is inferred. The three marginal source centers retain their separate parent
global certificate. Remaining states keep the unresolved global question.

## Arithmetic and evidence

The primary reuses pinned24term logarithm/Machin-pi routines. The auditor uses
the accepted96term reciprocal-log route and independently encloses pi through
4*(atan(1/2)+atan(1/3)). It verifies every coefficient card, admissible width,
mass identity, square-root support, energy upper witness and case classification.
It does not import the primary field constructor or optimizer. The source and
written variational identities are shared; this is not a formal proof checker.

Canonical trial JSON is compressed only for bounded storage. Replays recompute
every logical byte and state, comparing uncompressed canonical data. Original
gzip containers are hash-bound separately; compression reproducibility is not
substituted for scientific replay. All source states and earlier failures remain.
No new source download, empirical calibration, physical composition mapping,
material/surface/elastic/thermal identification, kinetics, OCV or pack transfer.
