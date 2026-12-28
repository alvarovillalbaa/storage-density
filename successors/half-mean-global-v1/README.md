# EN02 equilibrium classification at half composition

Version `en02/half-mean-global/1.0.0` classifies global minimizers of the
closed one dimensional regular-solution functional at mean (1/2). For
positive stiffness at or above (2(w-2)), the uniform state uniquely
minimizes the energy. Below that threshold the two reflected fundamental
profiles are the only global minima. The derivation covers all admissible
fields. [Proof](reference.md) · [Frozen protocol](protocol.json)

The application closes four old finite-profile gaps and 15 grid decisions.
It retains all 67 period jobs, 70 half-mean grid roles, 12 infinite limits
and 23 absent legacy orbits. The two original runs and both interpreter
replays reproduce the complete study and audit. The separate audit uses the
written theorem and accepted period enclosures as premises. [Findings](../../docs/results/2026/11-24/half-mean-global-findings.md)

Reproduce with Python 3.11 or 3.12 in this directory.

```sh
python3 -B -m unittest discover -s tests/unit
python3 -B run.py replay study --freeze-sha256 e969406b5f4cc4484d84889cb8b473bea7ab2d25624479173bce836e141a50b4 --study-sha256 abf24fa2c16b923615374f444b4649b4b8a746e1b23d05cc43132515db66aeb2
python3 -B run.py replay audit --freeze-sha256 e969406b5f4cc4484d84889cb8b473bea7ab2d25624479173bce836e141a50b4 --study-sha256 abf24fa2c16b923615374f444b4649b4b8a746e1b23d05cc43132515db66aeb2 --audit-sha256 411efbf600a7ceb0abff6adbfabd3da9884ef992f68f5fabeb081c6da2afb504
```

The model assumes positive stiffness, a scalar composition and free boundary
values. Unequal means, physical coefficients and kinetic stability remain
open. [Verification](../../docs/results/2026/11-24/half-mean-global-verification.json)
