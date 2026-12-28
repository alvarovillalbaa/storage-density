# Global positive-rate relaxation certificates

Last updated: 2026-11-20

This additive successor repairs all108exposed catalogue duals into whole-trace
certificates valid for every positive finite relaxation rate. All18source
traces,54windows,23empty fallback seeds and162budget roles remain. Signed
monotone ratio covers include zero and infinite rate limits. Accepted old
full-point positive witnesses and shape proofs are reused explicitly.

Read [protocol](protocol.json),[derivation](reference.md),[source review](source-review.json),
[source binding](source-binding.json) and [freeze](freeze.json). The
[complete report](results/study.json),[bounded cover tape](results/covers.json.gz)
and [audit](results/audit.json) preserve every repair/gap and window decision.
See [findings](../../docs/results/2026/11-20/continuum-dual-findings.md).

```sh
python3 -B -m unittest discover -s successors/continuum-dual-v1/tests/unit
python3 -B successors/continuum-dual-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/continuum-dual-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

This class assumes nonnegative initial polarizations;it does not characterize
general passivity. Mathematical compatibility or all-rate exclusion does not
identify physical RCparameters,equilibrium,chemistry,pack performance or a
violation mechanism. Numerical gaps,unresolved realization,source limitations,
old failures and native outcomes remain explicit. Operating authority is none.
