# Finite positive-exponential fits and exact dual certificates

The [parent derivation](../passive-relaxation-v1/reference.md) owns orientation,
source limits and the decreasing/convex lower bound. Its raw source bodies,
README,license and citation were reopened;the workbook/Header remain unread.
Source attribution:Voicila,Enache,Vilciu,Seritan(2026),
[DOI10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82),
[CC BY4.0](https://creativecommons.org/licenses/by/4.0/),and the related
[Voicila et al.(2025),Batteries11(5),186](https://www.mdpi.com/2313-0105/11/5/186).
Derived fits are modifications without endorsement,not new measurements.

The [Kirk,Please and Chapman abstract](https://arxiv.org/abs/2104.12626),
reopened2026-11-20,discusses particle heterogeneity as a modeled explanation of
slow relaxation. Only that abstract was read. No model,parameter,physical rate
or experimental conclusion from that paper is transferred to these LFP curves.

## Declared class and exact-time inputs

For each window let u_i=t_i−t_0 using printed rational hours,and orient y_i=V_i
after charge,y_i=−V_i after discharge. At fixed positive tau_k approximate
y_i by L+sum A_k exp(−u_i/tau_k),with A_k≥0 and free L. Positive amplitudes
are an extra premise;passivity alone permits mixed initial polarizations.
The7mode catalogue has tau=(1/60,1/12,1/4,1,4,16,64)h. The13mode catalogue
adds(1/30,1/6,1/2,2,8,32)h. These are sensitivity choices,not inferred rates.
Every point is retained in each0..24h,12..24h and23..24h window.

Minimize eta≥0 subject to |L+sum A_k phi_ik−y_i|≤eta at every included point.
An arbitrary finite catalogue does not exhaust passive spectra. Passing proves
existence of a curve in this declared mathematical class within a deterministic
allowance;it does not identify R/C elements or a physical mechanism. Failing
excludes only this catalogue unless the older broader shape bound itself fails.
Neither L nor a slow fitted amplitude is an equilibrium estimate.

## Sparse dual and robust true-exponential transfer

For any signed q_i with sum q_i=0,sum|q_i|≤1,and
sum_i q_i phi_ik≤0 for each mode,any admissible positive-mode approximation g
satisfies sum q_i g_i≤0. Thus
sum q_i y_i≤sum q_i(y_i−g_i)≤eta. This supplies a global lower bound for
the finite catalogue,without importing the optimizer into the checker.

The seed LP uses phi_ik replaced by44bit dyadics z_ik. It scales voltages to
mV for numerical search,then recovers sparse dual multipliers by exact linear
algebra and checks every dual sign,column and normalization. An invalid exact
dual is not accepted;the previous shape lower bound is retained as fallback.
Primal amplitudes/intercept are rounded to2^-40mV,and all source residuals are
recomputed exactly. The larger catalogue also retains the embedded coarse
primal if it supplies the smaller valid upper bound. This preserves a known
witness,not an optimality claim.

The coefficient allowance eps=2^-42 is independently proved to contain every
true exponential relative to its stored dyadic. For x<64,reduce x/2^k≤1/8;
the20th even alternating Taylor sum bounds exp(−x/2^k) above and the21st
odd sum bounds it below. Repeated nonnegative squaring with outward96bit
dyadic rounding preserves enclosure. For x≥64,e>2 gives
0<exp(−x)≤exp(−64)<2^-64. Thus no underflow is interpreted as exactly zero
physical exponential response.

A primal upper is max_i|L+sum A_k z_ik−y_i|+eps*sum A_k. For a rounded-grid
dual,zero active moments need additional protection. Mix it with fraction
gamma=2^-24 of q_mon=(-1/2 at start,+1/2 at end). Each positive-time
exponential has a strictly negative q_mon moment. For the actual mixed q,
verify sum_i q_i z_ik+eps*sum|q_i|≤0 for EVERY mode. These inequalities
make the mixed dual feasible for the true exponentials. No sign is inferred
from floating-point near-zero values.

Take the maximum of zero,the accepted parent shape optimum and the robust
dual objective as the lower bound. The old decreasing/convex optimum applies
because every declared positive exponential sum lies in that shape class.
The independent auditor rechecks all54old primal/dual shape certificates on
the printed points. The new gap target is1e-7V,an arithmetic resolution target,
not sensor precision. Wider gaps remain NUMERICAL_GAP_OPEN. Budget tests use
upper≤budget for compatibility,lower>budget for catalogue refutation,and
UNRESOLVED otherwise. All0/0.1/1mVbudgets are authored sensitivities.

The audit imports neither the new LP solver nor the model/study. It checks
all true exponential coefficients,whole-point primal/dual inequalities,
complete prediction-enclosure hashes,source identities and every matrix row.
Pinned old source parsers,Fraction arithmetic,serialization and written duality
are shared explicitly. This is numerical/algebraic certificate checking,not
an independent arithmetic library,proof assistant or physical validation.
No physical noise,spectrum bounds,equilibrium,Wh/kg,pack performance,
prospective validation or operating authority follows. Source review and
independent metrology remain prerequisites for physical inference.
