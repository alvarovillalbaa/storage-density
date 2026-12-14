# Matched current timing and profile sensitivity

The [previous excitation study](../rc-excitation-v1/reference.md) found that
unknown initial polarization and charge-trend compensation can absorb much of
the RC feature on exposed current histories. This successor changes the input
question rather than fitting those voltage labels again. It enumerates an
authored finite current library with the same total charge,peak and integral
of current squared in every pattern.

Twelve 50-second slots contain six zero-current slots and six slots at 2 A.
Thus every pattern has charge600As,peak2A and integralI²dt1200A²s. Those three
equalities do not imply equal real energy,polarization loss,temperature or aging.
No actual device envelope is provided and no waveform is issued to hardware.

Let a be a known held-state retention. The exact zero-initial RC feature is
`x_k=a*x_(k-1)+(1-a)*I_(k-1)`. At each slot end the sample is taken before the
next jump. The anchor at t0has current0. A separate unknown initial polarization
contributes `p0*g_k`, with `g_k=1-a^k`, to the anchored voltage difference.
The circuit feature x0=0 does not assert a physically relaxed initial state.
The anchored model has nuisance columns `z,z²,I/2,g`, where z is planned charge
divided by the same600As for every design. Scaling charge/current columns does
not change their linear span. There is no constant-intercept nuisance because
the initial voltage anchor is assumed exact in this mathematical problem.

For target x and background matrix B, compute
`G=min_c ||x-Bc||²/12`. Free initial polarization adds the g column; the
known-zero control omits it. Consequently `0<=G_free<=G_known`. With a constant
current I, x=I*g and free initial polarization removes all Rp information when
the remaining model assumptions hold. This is an exact null direction,not an
empirical resistance confidence interval.

For an Rp change delta, unconstrained nuisance compensation produces minimum
model-voltage-change RMS `abs(delta)*sqrt(G)`. Coefficient sign/domain constraints
could change that profile; they are not silently treated as satisfied here.
No observed voltage,temperature,Capacity or fitted coefficient enters G. Equal
row weights are a declared deterministic norm,not an independent-noise model.

Four exact retention cards are fixed:1/2,3/4,7/8 and15/16. They correspond to
`tau=-50/log(a)` seconds but are used as rational inputs directly. No numerical
exponential approximation or continuous-tau robustness claim enters the proof.
The objective is to maximize the minimum free-initial G across these four cards
over all924patterns. Every exact maximizing tie remains; the known-zero control
has its own separately reported maximin. The complete enumeration establishes
finite-library optimality only,with no wider waveform or physical optimum.

The primary route forms exact orthogonal nuisance vectors and computes residuals
directly. The independent route reconstructs x by finite convolution,forms exact
normal equations and obtains the residual from the Schur expression
`x'x-(B'x)'c`. Gauss-Jordan rank handling retains dependent background columns;
free coefficient coordinates are assigned zero for solving but remain
unidentified. Equality of projected norms does not identify those coefficients.

Four prespecified block/alternating patterns share the same resource equalities
and provide descriptive comparisons. Their ratios are reported only with
positive denominators. Neither winner selection nor resource/probe timing is
altered after calculation. All source studies and the B0045–B0048 acquisition
registration remain untouched,with the new DNS failure recorded separately.

As context,[Grandjean,McGordon and Jennings (2017)](https://www.mdpi.com/1996-1073/10/1/90)
distinguish structural uniqueness from data-dependent numerical identifiability
in equivalent-circuit models. No parameters,measurements or experimental
instructions from that paper enter this finite projection benchmark,which
claims neither a new general identification theorem nor physical calibration.
