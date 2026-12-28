# An all-field lower bound from block means

Last updated: 2026-11-19

This is a mathematical extension of the [parent functional](../stationary-branch-v1/reference.md).
No material parameter or empirical datum is fitted. Let

```
E[c]=integral_0^1(W_w(c)+b/(2*pi^2)*c'^2)ds,
W_w(c)=c*ln(2c)+(1-c)*ln(2(1-c))-w*(c-1/2)^2,
c in H1(0,1),0<=c<=1,integral c=1/2,0ln0=0.
```

Natural Neumann conditions arise variationally;endpoint composition is free.
All19 existing stationary fundamentals supply accepted positive b intervals
and relative energy enclosures. The unknown exact b lies in its parent interval.
Their numerical energy signs and global-minimum statuses remain unchanged.

## Continuous lower relaxation

Put `d=max(0,2w-4)`. Since `W''=1/c+1/(1-c)-2w>=-d`,semiconvexity gives
`W(y)>=W(x)+W'(x)*(y-x)-d*(y-x)^2/2`. It extends to endpoints by continuity.
Divide the unit interval into N blocks of length h and denote their means mi.
Integrate that inequality with x=mi. The linear term vanishes. The sharp
mean-zero block Poincare inequality gives

```
integral_block(W(c)) >= h*W(mi)-d*h^2/(2*pi^2)*integral_block(c'^2).
```

For reference,the primary paper by Ferone,Nitsch and Trombetti,
[arXiv1207.0680v2](https://arxiv.org/pdf/1207.0680),Introduction Eq1.2 and the
following interval discussion,records the constant h/pi for an interval. This
source was inspected as mathematical context,not physical validation. The same
inequality follows from the first nonconstant Neumann cosine mode.

Adjacent means satisfy `mi+1-mi=integral wi*c'`,where wi is the unit-height
tent on the two adjacent blocks. Since `integral wi=h`,weighted Cauchy gives
`(mi+1-mi)^2/h<=integral wi*c'^2`. The tents sum to at most1,including the
two outer blocks. Hence `sum(diff mi)^2/h<=integral c'^2`. If `b>d*h^2`,

```
E[c]>=h*sum W(mi)+(b-d*h^2)/(2*pi^2*h)*sum(mi+1-mi)^2.
```

Use the parent b lower endpoint and an upper bound for pi;the coefficient
remains a lower bound. If this grid condition fails,discard the gradient
term only before the negative-coefficient step and use the unconditional
bulk bound instead. Never multiply the tent inequality by a negative factor.

## Composition and mass relaxation

Every block mean belongs to at least one closed bin `[k/K,(k+1)/K]`.
At its center x and radius r=1/(2K),a lower bound throughout the bin is
`Lk=W_lo(x)-max(abs(W'_lo(x)),abs(W'_hi(x)))*r-d*r^2/2`.
This is the minimum of a concave quadratic tangent lower support on that bin.
Adjacent bin distances are `max(0,abs(k-l)-1)/K`;touching bins have zero minimum
distance. A path of bin labels S=sum k can contain the required block inventory
only if `NK/2-N<=S<=NK/2`. Endpoints are included. This admits every continuous
field's bin path;some admitted paths may have no common continuous realization,
which makes the bound weaker but preserves its lower direction.

For positive integer scale M,set

```
Bk=floor(M*h*Lk),
A=floor(M*(b_lower-d*h^2)/(2*pi_upper^2*h*K^2)).
```

Every path has integer lower cost `sum Bk+A*sum(max(0,abs(k-l)-1)^2)`.
Flooring A before multiplying by a nonnegative integer square is conservative.
The exact minimum of those costs over all admitted paths,divided by M,is
therefore a lower bound on the full continuous minimum,not just a discretized
profile search. The closed-bin and resource relaxations are explicit sources
of slack. Refinement is not assumed monotone;use the maximum of the three
independently valid bounds.

## Integer Bellman calculation and independent route

The state holds number of blocks,total bin-index resource and last bin.
It starts with `V1[k,k]=Bk` and has the exact recurrence
`Vi+1[S+k,k]=Bk+min_l(Vi[S,l]+A*max(0,abs(k-l)-1)^2)`.
Unreachable states use a fixed infinity sentinel. Finite values remain far
below that sentinel;all state-table hashes include their signed-int64 encoding.

For the primary transform,first replace each cost by the minimum of it and its
two neighbors. A squared-distance transform of that widened cost is exactly
the required interval-distance transform. It is evaluated by an integer
lower envelope of parabolas. The source for this algorithmic context is
Felzenszwalb and Huttenlocher,[Distance Transforms of Sampled Functions](https://cs.brown.edu/people/pfelzens/papers/dt-final.pdf),
Section2.1. The implementation here uses rational/integer crossover positions;
no code or measurement dataset was copied.

The independent audit instead evaluates the convex cost directly by recursive
monotone row minima. For ordered bins,the cost matrix is Monge because its
distance penalty is discretely convex;adding arbitrary source costs preserves
the property. Leftmost minimizing source indices are nondecreasing,so the
divide-and-conquer restriction retains an exact minimum. Exhaustive small
authored vectors and brute-force path controls check both routes. Each complete
audit rebuilds all finite states,all integer coefficients,level hashes and the
terminal minimum. It shares these variational inequalities and accepted parent
enclosures;it is not a formal theorem checker.

Both arithmetic routes reduce logarithm arguments into[1,2] by powers of2,
then use the positive atanh series with a geometric tail. The primary uses24
terms;the audit uses32 and a separate implementation. Machin pi and
`4*(atan(1/2)+atan(1/3))` provide independent enclosures. No floating-point
rounded value enters a Bellman cost.

## Meaning of the gap

For a parent profile with energy interval[Plo,Phi],let L be the best lower
bound across resolutions. The true minimum lies in `[L,min(0,Phi)]`,using
the uniform field as another admissible competitor. The profile's excess
energy is at most `Phi-L`. This finite gap does not prove it is exactly a
global minimum;the parent's NOT_DETERMINED label remains. Near-zero parent
energy enclosures stay numerically indeterminate where originally so recorded.

No physical composition/OCV correspondence,gradient length,temperature,
mobility,phase map,kinetics,storage density,usable energy or aircraft coupling
is inferred. Earlier measured-data failures and synthetic results remain
unchanged. Primary paper bytes were not captured as new evidence;links identify
the inspected mathematical references only.
