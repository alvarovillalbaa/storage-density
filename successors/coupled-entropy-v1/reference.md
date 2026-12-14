# A global entropy remainder coupled to the Neumann spectral gap

Last updated: 2026-11-21

Keep the [parent functional](../gradient-thresholds-v1/reference.md):
E_b[c]=int[f_w(c)+b*c_s^2/(2*pi^2)]ds on[0,1],0<=c<=1,
c in H1,mean m fixed and endpoint compositions free. Here
f_w(c)=h(c)+w*c*(1-c),h(c)=c*ln(c)+(1-c)*ln(1-c).
The regular-solution/gradient context is the same as
[Burch and Bazant2009,Eq1/5](https://arxiv.org/html/0906.3869v1).
No material coefficient or measurement is imported from that paper.

## The entropy support has a global quartic remainder

For0<m<1,m!=1/2,put d=1-2m and
kappa=2*ln((1-m)/m)/d. The polynomial
P(c)=h(m)+hprime(m)*(c-m)+kappa*(c-m)^2/2 matches both h and hprime
at m and1-m. This uses entropy symmetry and kappa*d=-2*hprime(m).
Although four Hermite conditions are imposed,the cubic term vanishes.

For any distinct c in(0,1),subtract from h-P the multiple of
(x-m)^2*(x-(1-m))^2 that makes it zero also at c. There are two
double zeros and one further zero. Four applications of Rolle's theorem,
counting multiplicities,give a fourth-derivative zero in their convex hull.
Consequently

```
h(c)-P(c)=h''''(xi)*(c-m)^2*(c-(1-m))^2/24
         >= (4/3)*(c-m)^2*(c-(1-m))^2.
```

Indeed h''''(c)=2/c^3+2/(1-c)^3>=32. If s=c*(1-c),its excess over32
equals(1/4-s)*(32*s^2+8*s+8)/s^3>=0. Coincident c values follow by
continuity;endpoint c=0,1 follow by the continuous entropy limits. At m=1/2
the same inequality follows from fourth-order Taylor remainder,with the
odd derivatives at the center zero. DLMF section3.3(vi) points to Hermite
references;the argument above supplies this particular remainder directly.
It is not a claim that the linked page proves the application.

## Spatial variation prevents simultaneous saturation

Let u=c-m,A=int u^2>0,phi=sqrt(2)*cos(pi*s),a=int u*phi,
v=u-a*phi and t=norm(v)_2/sqrt(A). Then0<=t<=1 and mean(v)=0.
The cosine-form expansion for H1 on free endpoints gives

```
int u_s^2/pi^2 >= A*(1+3*t^2).
```

No pointwise Neumann boundary derivative is required of arbitrary H1trials.
The factor3 is the gap between the first two squared mode indices,4-1.
Bounded composition gives A<=m*(1-m) and norm(u)_infty<=M=max(m,1-m).
Because int phi^3=0,

```
int u^3 = int v*(u^2+a*u*phi+a^2*phi^2).
```

Cauchy-Schwarz,the bounds |a|<=sqrt(A),norm(phi)_infty=sqrt(2),
norm(phi^2)_2=sqrt(3/2),and norm(u^2)_2<=M*sqrt(A) yield

```
|int u^3| <= A*t*[M+(sqrt(2)+sqrt(3/2))*sqrt(A)]
           <= A*C*t,
C=M+(sqrt(2)+sqrt(3/2))*sqrt(m*(1-m)).
```

Thus R=int u^2*(u-d)^2=int u^4-2*d*int u^3+d^2*A is strictly greater
than A*max(0,d^2-2*abs(d)*C*t). On the positive branch,int u^4>0 supplies
strictness. On the other branch,R>0:otherwise u takes only0 and d almost
everywhere;their common sign and mean(u)=0 force u=0,contrary to A>0.
The d=0 case has R=int u^4>0 directly.

Combining the entropy and gradient bounds therefore gives

```
(E_b[c]-f_w(m))/A >
 [b*(1+3*t^2)-D+(8/3)*max(0,d^2-2*abs(d)*C*t)]/2,
D=2*w-kappa.
```

This is an all-field inequality,not a mode truncation or sampled profile test.

## A scalar sufficient threshold and exact dual certificates

For the56open off-half source views,D>0 and d!=0. Use accepted D_upper
and a new certified C_upper. Increasing these makes the sufficient threshold
no smaller. Put L=8*d^2/3,K=16*abs(d)*C_upper/3,t0=L/K. The scalar
upper problem is

```
U = max_(t>=0) [D_upper-max(0,L-K*t)]/(1+3*t^2).
```

Here0<t0<1. On the tail t>=t0,the expression is D_upper/(1+3*t^2),
so its maximum is at t0. On[0,t0]put A0=D_upper-L. If the numerator
of the derivative K-6*A0*t0-3*K*t0^2 is nonnegative,the maximum is at t0.
Otherwise the interior maximum is(A0+sqrt(A0^2+K^2/3))/2. The primary
encloses the radical and rounds its upper outward. A rational t witness gives
the accompanying lower for this auxiliary scalar maximum. It is NOT an
admissible composition field or a new lower bound on the true critical b.

The separate audit avoids that maximizer formula. An upper U is valid iff

```
U*(1+3*t^2)-A0-K*t >=0 for0<=t<=t0,
U*(1+3*t0^2)-D_upper >=0.
```

The first exact rational quadratic is checked at endpoints and its possible
minimum K/(6U). The second certifies the entire monotone tail. The rational
witness is checked against the lower and the fixed numerical-width target.
Consequently uniform is uniquely global at every b>=U,including equality.
The certificate is sufficient;the actual critical stiffness can be lower.

For any registered midpoint b between this upper and the old sufficient
boundary lower endpoint,the stronger explicit estimate is
E_b[c]-f_w(m)>=(b-U)*int(c-m)^2/2. This is dimensionless L2coercivity,
not a physical barrier,temperature tolerance or kinetic relaxation rate.

## Retained scope and independent arithmetic

Every old critical lower,87zero and four positive identifications are reused.
All1470old labels stay verbatim;new uniform certificates are recorded separately.
Old non-global states must never become newly certified global states.
No old catalogue,lower witness,zero-gradient proof or stationary optimizer is
globally rerun or replaced. The56exact phase boundaries remain unestablished.

Primary constants use96bit integer root bounds. The audit uses independently
certified Decimal root proposals,160term signed power-of-two logarithm bounds
for all21accepted kappas,and exact scalar endpoint/vertex duals. Source IO,
the entropy/spectral derivation and parent proofs remain shared. These checks
are not a formal proof assistant or independent physical validation.
No material gradient coefficient,particle size,mobility,seconds,nucleation,
hysteresis,voltage,Wh/kg,pack improvement,native admission or operating authority
is inferred. Physical calibration and the full phase map remain open.
