# A short shared voltage correction fits six excluded GITT rests

All six archived discharge rests excluded by the monotone-concave model
at ±1 mV admit a fit over the first two hours when one pair of consecutive
readings shares an upward correction. The smallest corrections range from
0.210 to 0.460 mV. A single corrected reading fits only three rests, even
when its correction has no amplitude limit. The ±1 mV allowance applies
to all readings after correction. The rest roster and source timestamps
come from the [Yuan and Stein archive](https://zenodo.org/records/17201475).

| Archive file and rest step | Smallest one-reading correction | Smallest two-reading correction | Seconds in the best pair | Three-hour halfwidth with the best pair |
|---|---:|---:|---:|---:|
| 11, 82 | Infeasible | +0.460000 mV | 48–49 | 16.484 mV |
| 13, 80 | Infeasible | +0.440909 mV | 38–39 | 18.402 mV |
| 13, 82 | +0.300000 mV | +0.300000 mV | 28–29 | 19.141 mV |
| 14, 82 | +0.369231 mV | +0.369231 mV | 6–7 | 14.893 mV |
| 16, 80 | +0.210000 mV | +0.210000 mV | 4–5 | 13.688 mV |
| 16, 82 | Infeasible | +0.368750 mV | 34–35 | 20.214 mV |

The three-hour observation was withheld from fitting. All six best-pair
intervals cover it with the original allowance, and all six halfwidths
exceed the 10 mV precision target. The precision shown is conditional on
the smallest fitted correction for each rest.

In the three rests that require a pair, the best corrected readings come
two seconds after the example pairs that could be discarded in the earlier
study. Either change restores shape compatibility. The readings alone
therefore leave the location and cause of the deviations unresolved.
[Earlier arbitrary-reading study](../12-02/yuan-gitt-sparse-reading-findings.md)

The audit checks all 732 eligible block placements, including pairs that
cross second 60. Each contradiction already occurs in the first minute,
so blocks beginning later cannot repair it. The audit checks 769 affine
chord constraints, which exclude every possible offset for 716 placements
and prove the exact minimum for the other 16. Feasible curves attain each
minimum and both forecast endpoints. Replay from hash-pinned bytes uses
the existing archived voltage source. These results establish consistency with a particular
error model on the same six rests. Actual instrument error, equilibrium
voltage and transfer to new specimens remain open.

[Frozen method](../../../../successors/yuan-gitt-block-bias-v1/README.md) ·
[First result](../../../../successors/yuan-gitt-block-bias-v1/results/study.json) ·
[Verification](yuan-gitt-block-bias-verification.json)

From the EN-02 root, run the Gitless verifier with the frozen method and
result hashes.

```sh
python3.12 -B successors/yuan-gitt-block-bias-v1/verify_export.py \
  --freeze-sha256 99420caf2f014c8bd677fbe23d78f4911e85b51f047cb9a59a28b90e2460cd94 \
  --study-sha256 c3f8dc8d467e04e4818b9e8cb68a7fc80d5ecdd0790b455faf3cb20303daa810 \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
