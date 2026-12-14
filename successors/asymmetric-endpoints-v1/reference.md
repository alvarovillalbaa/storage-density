# Unequal endpoints without changing the closed energy model

This successor keeps the [finite-gradient functional](../finite-gradient-v1/reference.md)
and the [cosine parent's accepted classifications](../cosine-transition-v1/README.md).
Only the94previously unresolved strict-local uniform states receive a new search.
All1470source states remain;the other1376retain their prior proofs. The selection
is frozen from exposed parent outcomes,not an empirical holdout or new sample.

The endpoint catalog is the sorted union of the21source means and16legacy
endpoint values. Its25knots give300unordered pairs l<h:12symmetric and288
asymmetric. All pairs are retained for every target,including incompatible
inventories. Searching both subsets distinguishes asymmetry from merely adding
four more symmetric pairs. The legacy eight symmetric pairs are explicitly
rechecked against their accepted linear-family minimum enclosures.

For arbitrary0<l<m<h<1,define d=h-l,p=(m-l)/d. A linear ramp of width tau lies
between plateaus with lengths L=1-p-tau/2,R=p-tau/2. Thus

    L+tau+R=1,
    L*l+tau*(l+h)/2+R*h=m,
    0<tau<=2min(p,1-p).

The ramp average is(l+h)/2,which must not be replaced by1/2 for unequal
endpoints. The profiles are continuous static H1competitors. Corners and
zero-length plateaus are admissible in the free-endpoint energy problem;
natural Neumann conditions characterize stationary solutions rather than
restrict every comparison field. No constant chemical potential,dynamic no-flux
trajectory or physical interface is asserted.

Let f(c)=c ln c+(1-c)ln(1-c)+w*c(1-c),Fbar=integral_l^h f(c)dc/d. Direct
integration gives the exact uniform-relative energy

    DeltaE(tau)=C+A*tau+G/tau,
    C=(1-p)f(l)+p*f(h)-f(m),
    A=Fbar-(f(l)+f(h))/2,
    G=b*d²/(2pi²).

The inventory weights in C are essential. In the symmetric special case,
f(l)=f(h)and C reduces to the parent's f(l)-f(m). The primary evaluates Fbar
using the accepted logarithmic primitive. The independent audit uses the
trapezoidal Peano-kernel identity

    A=-1/(2d)*integral_l^h (c-l)*(h-c)*f''(c)dc.

Since f''(c)=1/[c(1-c)]-2w,and

    (c-l)*(h-c)/[c(1-c)]
      =1-l*h/c-(1-l)*(1-h)/(1-c),

integration yields the separate formula

    A=-1/2+[l*h*ln(h/l)+(1-l)*(1-h)*ln((1-l)/(1-h))]/(2d)+w*d²/6.

It reduces to the accepted symmetric audit identity when h=1-l. Different
primitive/kernel constructions and logarithm/pi arithmetic provide separate
numerical checks;the written integration and width theory remain shared.

For positive G,the minimum over0<tau<=cap is at cap if A<=0or G>=A*cap²,
otherwise it is C+2sqrt(A*G). Lower coefficient endpoints give a support valid
over the entire width interval. Upper endpoints evaluated at a positive
rational admissible width give an actual-profile upper bound. Correlation loss
only widens the enclosure. Primary outward96bit dyadics include an additional
grid unit on each side;80bit roots and separate96term log/pi checks retain
precision without unbounded evidence size.

Every target has positive first fixed-inventory Hessian,so the accepted local
argument gives a strict uniform local minimum. A negative actual-profile upper
energy proves it is not global. A symmetric-grid witness has its own label.
An asymmetry-only label requires negative asymmetric upper energy and a
nonnegative lower bound for every registered symmetric-family minimum. This
excludes those twelve families only;it does not exclude all symmetric fields,
continuous endpoint choices or other shapes. Failure of all300families leaves
global status unresolved and never supplies an all-field global certificate.

The [protocol](protocol.json),[study](results/study.json) and [audit](results/audit.json)
retain the complete source denominator and targeted trial payload. The audit
imports no new primary constructor/optimizer. Canonical source,written theory
and accepted elementary logarithm/width arguments are explicitly shared or
reused. All earlier global certificates,local exclusions,failed audits,
stationary-global questions,six numerical sign indeterminacies and measured-data
failures remain immutable. Gzip containers are separately hash-bound;logical
replays compare exact canonical uncompressed trial bytes.

All quantities remain dimensionless. No specimen identity,physical composition
mapping,metrology,surface/elastic/thermal effects,mobility,kinetics,barrier,OCV,
hysteresis,lifetime,pack performance,chemistry ranking,hardware qualification
or operating authority is established. The known continuum model context stays
in the owning parent reference;no new source body or physical coefficient is acquired.
