# Voltage shape during an active GITT pulse

The archived source describes GITT records of a 1 Ah NMC811/graphite pouch cell with nominal 1C discharges at 20 °C. The five files use different rest-duration labels. They do not establish independent specimens. [Source dataset](https://data.mendeley.com/datasets/98thdkgp8z/1) · [Electrical intake](../gitt-recovery-v1/README.md)

In an ideal semi-infinite diffusion approximation, voltage during an appropriate part of a galvanostatic pulse can be affine in square-root time. Finite geometry, interfacial charging and full-cell processes can alter this shape. This study checks the literal voltage shape at registered windows, with no inference of a solid-state diffusion coefficient or selection of a posterior fitting window for that purpose. [Horner et al., direct pulse and square-root fitting](https://arxiv.org/abs/2107.05835) · [Guo et al., intermittent current interruption and GITT comparison](https://www.nature.com/articles/s41467-023-37989-6)

## Declared source-clock model

An active core is a maximal contiguous interval of samples with recorded current magnitude at least 0.5 A. The first active sample defines recorded elapsed time t=0. When a preceding nonactive sample exists, assume the threshold crossing lies within the sample gap. If its delay before the first active observation is δ, the legal interval is [0,D], where D is the observed gap. This conditional rule does not calibrate the start of current actuation. The first core of each file has no predecessor and retains that absence. Fits at its first active timestamp are available as fixed-origin diagnostics.

Fit arbitrary offset and slope to the recorded voltage as functions of t and of sqrt(t+δ). The affine-time model absorbs a change of origin into its intercept. Use the full observed core and three closed source-clock windows, 0–30 s, 10–30 s and 10–60 s. A finite window is unavailable if the core does not span the full requested time or if it contains fewer than three samples. The current plateau flag requires every included reading to be within 0.005 A of literal −1 A. It stratifies interpretation and leaves every window in the ledger.

## Certified whole-onset bounds

For any three ordered times t_i<t_j<t_k define

    R(δ) = [sqrt(t_j+δ)−sqrt(t_i+δ)]/[sqrt(t_k+δ)−sqrt(t_i+δ)].

The affine prediction at j is the interpolation of those at i and k with weights 1−R and R. Therefore the signed voltage sag

    s [V_j−(1−R)V_i−R V_k],   s in {−1,1},

is at most twice the smallest possible maximum absolute residual. This follows by applying the same weights to the three residuals. Exact affine-time cases also use this inequality with R=(t_j−t_i)/(t_k−t_i).

R decreases with δ. Rationalizing both differences expresses it as (t_j−t_i)/(t_k−t_i) times the ratio [sqrt(t_k+δ)+sqrt(t_i+δ)]/[sqrt(t_j+δ)+sqrt(t_i+δ)]. The logarithmic derivative of each sum is the reciprocal of twice the product of its square roots. The numerator has the smaller logarithmic derivative. If a square root vanishes at the boundary, the inequality extends there by continuity. The signed voltage sag is consequently monotone on the whole allowed interval, with its direction determined by s(V_i−V_k). Its smaller endpoint bounds any closed subinterval from below.

The existing affine minimax hull solver proposes rational upper strips at dyadic approximations to the square roots, and supplies source triple candidates. Every upper strip is checked at directed enclosures of the real square roots. The fit starts with both legal onset endpoints. Each split obtains a triple at a midpoint and keeps its lower certificate on the half for which the signed sag grows away from the midpoint. The remaining subinterval is checked with the strongest available triple. The final cover contains all onsets, including every removed half, and its minimum certified lower bound is compared with the best legal upper strip. The independent auditor uses the equivalent rationalized ratio, a finer dyadic root enclosure, and both cell endpoints. It verifies the full closed cover and every sample for each retained upper strip. It does not run the optimizer.

The report distinguishes an exact affine-time optimum, an enclosed root-time optimum under the onset model, and unavailable timing or windows. Sharing a chosen residual budget does not separate two models if their optimum intervals overlap. Numerical tolerances only bracket the computed fit. The published data do not establish metrology, electrochemical phase assignments, compound ranking, physical diffusion identification or pack feasibility.
