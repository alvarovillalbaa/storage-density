# Unique uniform equilibrium at the linear boundary

Use the [accepted fixed-mass functional](../off-half-coexistence-v1/reference.md)
on the unit interval. Let $m$ be the mean, $u=c-m$ the zero-mean
deviation and $h(c)=c\log c+(1-c)\log(1-c)$ the mixing entropy.
Interaction is $w$. The stiffness $b$ multiplies
$\int (c')^2/(2\pi^2)$. At $B=2w-1/[m(1-m)]>0$ the quadratic
bulk term cancels the first Neumann mode. The excess energy is

$$
 E_B[u]=\tfrac B2 L+\int R_m(u),\qquad
 L=\int (u')^2/\pi^2-\int u^2 ,
$$

where $R_m$ subtracts the entropy Taylor polynomial through order
two. The inherited first-mode argument gives $b_{\rm crit}\ge B$.
Strict excess for every nonzero field at $B$ closes the threshold
and proves uniqueness including equality. Complementary means are
related by $c\mapsto1-c$. For the fixed-mass steady-state setting see
[Novick-Cohen and Peletier](https://doi.org/10.1017/S0308210500029747).

## Analytic certificate

The Taylor integral gives $R_m(u)\ge h'''(m)u^3/6+q(m)u^4$.
For $s=m-1/2$ let $t$ have density $4(1-t)^3$ on $[0,1]$.
Its first two moments are $1/5,1/15$, so
$\mathbb E[(s+tu)^2]\ge 2s^2/5=d$.
The rational function $(1/2+6y)/(1/4-y)^3$ is $h''''$ at
distance $\sqrt y$ from one half. Its power series has nonnegative
coefficients. It is increasing and convex for $0\le y<1/4$, so
Jensen's inequality gives $q(m)=(1/2+6d)/(24(1/4-d)^3)$.
Continuity extends the Taylor inequality to the closed composition
range.

For any zero-mean $u$, set $S=\int u^4$ and $T=\int u^2$.
The cubic-moment inequality is

$$
  \left|\int u^3\right|^2 \le \tfrac32 L S .
$$

When $L\ge 2T/3$ this is Cauchy–Schwarz. Otherwise decompose $u=o+v$
into its odd and even parts under spatial midpoint reflection. Put
$A=\int o^2$, $V=\int v^2$, and let $L_o$ be the odd contribution
to $L$. The even part has mean zero and modes $2,4,\ldots$, hence
$3V\le L-L_o$. The cubic moment is $\int v(3o^2+v^2)$.
If $L_o\ge L/2$, use $\int(3o^2+v^2)^2\le9S$ and $V\le L/6$.
If $L=0$, only the first cosine mode can appear and its cubic moment
is zero.

In the remaining case write $f=L_o/L<1/2$. Then $A>0$ and
$z=L_o/A\le 6f/(7+2f)\le f$, using $V\le (1-f)L/3$ and
$L<2T/3$. Write $o=\alpha\cos(\pi x)+j$ with $j$ in the odd modes
$3,5,\ldots$. Their weights give $\|j\|_2^2\le L_o/8$ and
$\|j\|_\infty^2\le L_o/2$. The latter follows from the telescoping
sum $\sum_{n=3,5,\ldots}2/(n^2-1)=1/2$.
Expanding $o^4$, using $\alpha^2\le2A$ and
$\cos^3\theta=(3\cos\theta+\cos3\theta)/4$ gives

$$
 \frac{\int o^4}{A^2}
 \le \tfrac32+\sqrt{z/2}+\tfrac32z+\tfrac12 z^{3/2}+z^2/16
 \le \tfrac74+\tfrac{77}{32} f
 \le 2+2f
 \le \frac{1-f}{1/2-f}.
$$

The second inequality uses $\sqrt{z/2}\le1/4+z/2$,
$\sqrt z\le3/4$ and $z\le1/2$.
For $k=9/[2(1-f)]$ this gives $(9-k)\int o^4\le9A^2$.
The variance of $3o^2+v^2$ is at most $kS$. After expanding,
the mixed and $v^4$ terms have coefficients $6\le6k$ and $1\le k$,
and centering subtracts $(3A+V)^2\ge9A^2$. Since $\int v=0$,
Cauchy–Schwarz gives the claimed bound with $Vk\le3L/2$.
Completing the square in $\sqrt L$ yields

$$
 E_B[u] \ge \left(q(m)-\frac{h'''(m)^2}{48B}\right) S .
$$

A strictly positive rational margin suffices for every admissible
field, including fields that reach either concentration endpoint.

## Full-amplitude certificate

Use $m<1/2$ by composition symmetry. The entropy has the even expansion

$$
 h(c)=-\log 2+\sum_{j\ge1}\frac{(2c-1)^{2j}}{(2j)(2j-1)} .
$$

Let $H$ be the first six nonconstant terms. Each omitted term has
nonnegative fourth derivative, so its third-order Taylor remainder
at $m$ is nonnegative. The partial sums converge on the closed
concentration range and the derivatives converge at interior $m$.
Thus for feasible $u$ we have $P(u)\le R_m(u)$ where

$$
 P(u)=H(m+u)-H(m)-H'(m)u-H''(m)u^2/2
             +(h'''(m)-H'''(m))u^3/6 .
$$

Even powers give $H''\ge4$ even outside the composition range.
For $|u|\le1$, $P''\ge-M$, with
$M=H''(m)-4+|h'''(m)-H'''(m)|$.

Let $a=2\int u\cos(\pi x)$. Spatial reflection permits $a\ge0$.
Because $c\ge0$ and $\int c=m$, $a\le2m$. On each registered
amplitude interval choose the polynomial trial
$v=a\cos(\pi x)+a^2(r\cos(2\pi x)+s\cos(3\pi x))$.
The certificate checks $\|v\|_\infty\le1$. This trial compares
polynomial lower energies. The Taylor bound for $P$ applies along
the entire segment between it and the admissible field.

The difference $u-v$ has only modes $n\ge2$. Write their cosine
coefficients as $d_n$, $D_n=B(n^2-1)$, and
$g_n=D_n v_n+2\int P'(v)\cos(n\pi x)$.
Orthogonality and the curvature bound give

$$
 E_B[u]\ge \tfrac B2 L[v]+\int P(v)+
          \sum_{n\ge2}\left(\tfrac12g_n d_n+
                    \tfrac14(D_n-M)d_n^2\right).
$$

All $D_n-M$ are positive once $3B-M>0$. Completing each square
gives the lower bound $\tfrac B2 L[v]+\int P(v)-
\sum_{n\ge2}g_n^2/[4(D_n-M)]$. Terms after mode 33 have
$g_n=0$ and nonnegative curvature cost. Thus the calculation
bounds the original unrestricted field, including all higher modes.
When $a=0$, the trial and residual vanish. The stricter quadratic
inequality gives positive excess for every nonzero $u$ in that case.

For $a>0$, divide the bound by $a^4$. The constant term of
$\int (v/a)^3$ vanishes, and every residual coefficient is divisible
by $a^2$. The quotient has degree at most 40.
A positive lower bound on its degree-40 Bernstein coefficients
proves positivity at every amplitude on each closed interval.
The audit reconstructs the polynomial from exact rational values
via product-to-sum identities and finite differences. The study
uses Laurent harmonics. The interval union covers $[0,2m]$.
The proof works for the full field space and uses exact polynomial
moments. [Frozen proposals](candidates.json)

At any closed boundary, minimizers at positive stiffness approaching
$B$ from below converge uniformly to the constant composition.
Their derivatives are uniformly bounded by the energy inequality and
the bounded bulk energy. By compactness and lower semicontinuity
every subsequential limit minimizes at $B$, where uniform is unique.
This describes static minimizers. Calibrated material properties
and time evolution require separate evidence.
