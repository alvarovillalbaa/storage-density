# Current-integral uncertainty needed to fit the GITT windows

At a 12.5 mAh span in relative initial charge, the flexible-history model
with local voltage-decline caps needs **46.2331%** of the available
intersample charge radius when its slope-rate limit is **2.25 times** its
within-file reference. At twice the reference, permitting the entire
endpoint-bounded radius still leaves the model infeasible.
[Frozen method](../../../../successors/gitt-current-width-v1/README.md)

The fraction applies to the half-width of each charge-increment interval
between selected pulse starts. Its center is the trapezoidal charge integral.
A fraction of zero fixes that integral, and one allows every increment
admitted by adjacent measured current bounds. Each file still uses one
cumulative current trajectory and every fit uses the same 39 windows
from five rest records. [NMC811/graphite data](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Predecessor](gitt-joint-current-findings.md)

## At a 12.5 mAh relative starting-charge span

Each rate multiple refers to the within-file reference of its own model.
Cells report the smallest fraction of the endpoint-bounded radius.
Both directed slope-band results round to the displayed values.

| Voltage-decline cap | Relaxation history | 1× | 2× | 2.25× | 2.5× | 3× | 4× |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Local | Flexible ratio 0–2 | Excluded | Excluded | 46.2331% | 19.7151% | 3.6789% | 0% |
| Local | Zero | Excluded | Excluded | 46.2331% | 19.7151% | 3.6789% | 0% |
| Local | Equal | Excluded | Excluded | Excluded | 59.4923% | 15.0843% | 0% |
| Removed | Flexible ratio 0–2 | 0% | 0% | 0% | 0% | 0% | 0% |
| Removed | Zero | 17.0792% | 0% | 0% | 0% | 0% | 0% |
| Removed | Equal | Excluded | Excluded | Excluded | Excluded | 19.4625% | 0% |

With no initial offset spread and each model at its own reference,
the uncapped flexible-history fit needs **31.8852%** of the radius and
the uncapped zero-history fit needs **94.7133%**. The four other
combinations are excluded even at full radius. With local caps, the
flexible and zero-history fits have the same reference and exactly the
same directed outcomes at all registered settings.

## Verification and applicability

Of the 42 model and budget comparisons, 27 have feasible witnesses
and 15 are excluded at full radius. Trapezoidal integration alone
suffices in 15 comparisons. Every finite minimum is enclosed by two
exact rational optima. The largest enclosure is below
`4.116e-12` in radius-fraction units.

The audit reconstructs 176,320 sampled currents, checks the 84 directed
results, and verifies parity with the earlier trapezoidal and joint-current
endpoints. The positive minima quantify sensitivity to the assumed
current path. Actual intersample current, absolute starting charge
and electrode diffusion remain unmeasured by this reanalysis.
[Exact witnesses](../../../../successors/gitt-current-width-v1/results/study.json) ·
[Verification](gitt-current-width-verification.json)
