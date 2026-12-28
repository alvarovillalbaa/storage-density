# Input excitation, initial-state nuisance and resistance sensitivity

This question reuses the frozen monotone charge/one-RC family at tau=100 s.
It changes neither earlier coefficients nor voltage scores. All four source
histories were exposed. Additional cell acquisition remains pending, and this
is an input-design diagnostic, not new-cell validation or parameter estimation.

With positive discharge current, let tau*z'=I-z, z(0)=0 and
g(t)=1-exp(-t/tau). The anchored voltage family is

`V=V0-B*s-R0*(I-I0)-Rp*z+p0*g`.

The eight columns B are the inherited monotone incremental-charge basis, without
Capacity or end-of-record normalization. The initial anchor eliminates the
unknown source level jointly with p0. This signed initial polarization is not
measured. The [earlier initial-state derivation](../initial-polarization-v1/reference.md)
explains this gain form and its physical-identification limits.

For a record, eliminate arbitrary p0 by orthogonal projection onto g. For any
feature column x, define `alpha_x=<g,x>/<g,g>` and `x_perp=x-g*alpha_x`.
For a constant input I0, z=I0*g, so free p0 removes all Rp sensitivity even if
all other coefficients are known. Dynamic variation rather than the constant
current level supplies remaining information in that conditional problem.

Each record receives equal weight within one source cell; source nonanchor
samples receive equal weight within that record. No independent-noise or
probability model is imposed. The 112 recordwise scalar diagnostics compare
the weighted RMS of z with the RMS of z_perp while all other coefficients are
known. This is an optimistic conditional sensitivity, not full identification.

For each of four cells and two initial-state cards, also let all nine shared
trend/ohmic coefficients vary freely. On raw or per-record projected features,
project z onto those nine background columns. If c is that projection, the
unit Rp direction is d=(-c,1) and its minimum unconstrained model-voltage-change
RMS is the norm of z-B*c. No observed voltage vector enters this projection.
Unknown initial states add one nuisance per record. Cross-cell sharing is not
assumed; any within-cell coefficient constancy remains a hypothetical model
restriction across the recorded aging history.

The primary uses scaled two-pass modified Gram-Schmidt and evaluates residuals
directly. Exact zero background columns are reported as unobserved with zero
compensation convention; that convention does not identify their coefficients.
Near-rank refusal remains a numerical failure. The independent Decimal80 path
rebuilds charge/exponential dynamics and uses unscaled Gram equations and a
Schur-complement/Gauss-Jordan route. Agreement is a numerical cross-check, not
a directed error enclosure or formal rank/identifiability proof.

Both signed ten-percent changes of the frozen monotone-RC Rp are declared before
capture. Background compensation is delta*d; in the free-state card, initial
polarization compensation in record r is delta*sum(alpha_rj*d_j). This keeps
the initial voltage anchor. A negative candidate coefficient denies an admitted
nonnegative-card witness. The unconstrained projection is not a constrained
optimum when a direction crosses that boundary. No bound on physical initial
stored energy or authentic prehistory is supplied by allowing p0 to vary.

The authored 10 mV model-to-model RMS difference budget is not sensor uncertainty,
measurement error, population coverage or an accuracy target. An admitted
witness only supplies two coefficient/state cards whose model paths differ by
that amount under the given inputs. Neither card is fitted to these voltage
labels, physically qualified or an identified resistance. Real OCV/SOC, nonlinear
tau identification, temperature/aging dynamics, chemical/thermal/lifetime models,
independent specimens and new-cell transfer remain outside this calculation.
