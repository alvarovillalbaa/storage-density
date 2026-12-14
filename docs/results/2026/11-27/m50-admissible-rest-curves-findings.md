# The LG M50 cell 02 voltage gap persists across admissible curves

Cell 02 needs an exact **±10.25 mV** test allowance when the other two
Warwick cells retain their minimum **±1.05 mV** training allowance. This is
the best attainable fit over all registered nonincreasing 60 s and 180 s
curves and all admissible charge alignments. The earlier deterministic
curve needed about ±12.35 mV. The cell remains incompatible with the
inherited **±9.45 mV** reference. Raising the training allowance from
1.05 to about **1.85 mV** is necessary and sufficient to attain that
reference, even with the original training charge alignment fixed.
[Warwick data](https://zenodo.org/records/4032561) ·
[Frozen method](../../../../successors/m50-admissible-rest-curves-v1/README.md)

| Held-out cell | Fixed training allowance | Best test halfwidth at fixed training alignment | Best test halfwidth across all training alignments |
| --- | ---: | ---: | ---: |
| 02 | 1.05 mV | 10.25 mV | 10.25 mV |
| 03 | 0 mV | (1.049, 1.051] mV | (1.049, 1.051] mV |
| 04 | 1.05 mV | (2.349, 2.351] mV | 0 mV |

Open intervals are rounded outward. For cell 04, freeing the training
charge alignment makes an exact test fit possible at the same training
allowance. The result depends on what charge alignments are admitted.
[Exact bounds and curve witnesses](../../../../successors/m50-admissible-rest-curves-v1/results/study.json)

After the 7.5 A discharge, cell 02 reads 2895.9 mV at the nominal 60 s
landmark. The largest training voltage at that delay is 2884.6 mV,
from cell 03 after its 7.5 A discharge. A nonincreasing curve evaluated
inside the training charge hull cannot exceed the largest training
upper band. The training and test halfwidths must therefore sum to
at least **11.30 mV**. Exact charge coordinates and finite-slope curves
attain that sum under both the fixed and free alignment arms for
cell 02. [Prior fixed-curve result](m50-fixed-curve-transfer-findings.md)

The audit independently reconstructed 18,935 logged rows and checked 12
bound pairs and 288 voltage witness values. The attaining fits use the
held-out voltages to select compatible curves and offsets. These are
retrospective bounds on the registered curve family. An independent
matched GITT campaign and measured starting SOC remain open.
[Verification](m50-admissible-rest-curves-verification.json)
