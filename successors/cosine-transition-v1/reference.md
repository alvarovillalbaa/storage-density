# Cosine transitions in the unchanged closed gradient model

Keep the [finite-gradient functional](../finite-gradient-v1/reference.md)
E[c]=integral[f(c)+b*c_s²/(2pi²)]ds on[0,1],mean m,f(c)=c ln c+(1-c)ln(1-c)+
w*c(1-c). No physical scale or parameter is assigned. The inspected primary
[Burch and Bazant paper](https://arxiv.org/html/0906.3869v1),read2026-11-19,
supports the gradient free-energy and regular-solution context in Eqs1and5,and
distinguishes the closed zero-flux case from reacting boundaries in Eqs6-7.
Its specimen coefficients,material lengths,figures and reaction results are
not imported. No source body is newly archived. The trial-family calculation
below is derived here,not asserted as a reproduction of the paper.

For each of the [parent's eight endpoint pairs](../off-half-competitors-v1/reference.md)
l<h=1-l,let d=h-l,p=(m-l)/d. Use left/right plateau lengths
L=1-p-tau/2,R=p-tau/2 and the transition

    c=l+d*(1-cos(pi*u))/2, u=(s-L)/tau in[0,1].

Its average composition is1/2. Thus the same exact identity
L*l+tau/2+R*h=m holds,and admissibility is precisely
0<tau<=2min(p,1-p),with l<m<h. Zero-length plateaus are allowed. The whole
profile is C1,has zero slope at joins and domain endpoints,and is H1-admissible.
That regularity does not make chemical potential constant or supply a nonlinear
trajectory. In particular curvature/chemical-potential jumps at joins are not
silently promoted to a dynamic solution or stationary interface.

Direct integration of sin² gives

    integral_transition c_s² ds = d²*pi²/(8*tau),
    gradient energy = G/tau, G=b*d²/16.

This is larger than the linear ramp's gradient term at the SAME width. The
bulk-potential average also changes,and the best widths can differ. No universal
energy advantage of smoothing is assumed. The comparison minimizes each family's
energy over its entire admissible width interval and keeps every paired result.

For the bulk integral set q=2sqrt(l*(1-l)),r=d/(1+q),with0<r<1. The transition
composition can be written c=(1+r²-2r*cos(theta))/(2*(1+r²)). The uniformly
convergent Fourier expansion of ln(1-2r*cos(theta)+r²)has cosine coefficients
-2r^n/n. Multiplying by c and averaging over theta in[0,pi]leaves only the
constant and first harmonic. Symmetry supplies the second entropy term,so

    mean[c ln c+(1-c)ln(1-c)]
      = -ln2-ln(1+r²)+2r²/(1+r²)
      = ln((1+q)/4)+1-q.

Also mean[c(1-c)]=1/4-d²/8. If Fbar is the resulting mean transition potential,
the exact excess energy is therefore

    DeltaE(tau)=C+A*tau+G/tau,
    C=f(l)-f(m), A=Fbar-f(l).

This uses the same plateau potential,inventory and system boundary as the
linear parent. With G>0,the minimum over0<tau<=cap is at cap when A<=0or
G>=A*cap²,and otherwise is C+2sqrt(A*G). The lower calculation uses lower
coefficient endpoints;the upper calculation evaluates upper endpoints at an
actual positive rational width. This supplies a continuum lower support and
an admissible-profile upper witness,not just sampled-width scores. A negative
upper energy excludes uniform global minimality;nonnegative lower energy only
excludes this particular endpoint/shape family.

The primary encloses q on an80bit square-root grid,uses the q identity and
accepted24term logarithms,and rounds all potential/coefficient intervals outward
to96bit dyadics. The mean entropy decreases in q because its derivative is
-q/(1+q). The separate audit encloses sqrt at96bits and uses the r identity,
whose derivative2r*(1-r²)/(1+r²)²is nonnegative. It uses accepted reciprocal-first
96term log arithmetic. Different monotone endpoint substitutions therefore
produce independent tighter enclosures within the primary cards. G is exact;
no numerical pi enclosure enters this family's gradient card. The elementary
width-support and negative-mode arguments are explicitly inherited.

All1470source states and11760endpoint slots remain. The accepted linear-family
payload is bound by hash and replayed,with identical inventory eligibility.
Disjoint minimum-energy enclosures classify paired shape order;overlap remains
overlap. The final uniform-state label combines both families and never retracts
a previous certificate or exclusion. The1072all-field global certificates and
288negative-mode witnesses remain accepted. Additional strict-local/non-global
labels require positive first Hessian and an actual negative cosine witness;
all old16strict-local/non-global certificates remain even if this new family
does not improve them. A local/global distinction is variational only.

The [protocol](protocol.json),[study](results/study.json) and [audit](results/audit.json)
preserve first outcomes. The audit imports no new primary constructor/optimizer;
canonical inputs,written theory and accepted logarithm/width/negative-mode
arguments are shared or reused. This is not a formal proof checker. Logical
JSON replays compare decompressed canonical bytes;original gzip containers have
separate hashes. No new physical composition mapping,metrology,geometry,
surface/elastic/thermal effects,mobility,kinetics,barrier,OCV,hysteresis,pack
prediction,chemistry ranking,hardware qualification or operating authority
follows. The finite-domain global phase problem remains open where not certified.
