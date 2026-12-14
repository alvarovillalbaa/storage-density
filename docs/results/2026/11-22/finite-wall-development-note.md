# Finite-interface development and metadata corrections

All mathematical corrections below occurred before the local freeze and before
the complete60-role matrix. Source intervals, old science and first outcomes
were never overwritten.

1. The first launcher template accidentally referred to itself while importing
   shared IO. It terminated with RecursionError before the science stage or
   source capsule existed. The initial launcher and a structured failure record
   are retained at the workspace evidence root. The prior helper/receipt paths
   were restored explicitly. The large repeated terminal trace was truncated;
   a full trace is not claimed to be persisted.
2. The first30-control run required a192bit integer-log interval to fit inside
   a raw64digit Decimal interval. That precision ordering is invalid. The
   corrected controls check raw-interval overlap and containment after the
   actual80bit output rounding. The original test file and failed receipt
   remain; the31-control successor passes.
3. The34-control source-backed run exposed a genuine resolution issue: old
   quantile point boxes were too wide to determine a finite turning point to
   the1e-12 target. The initial kernel/test and failed receipt remain. Four
   contained96bit binodal refinements and128bit Taylor minimum enclosures now
   derive the quantile depth independently of those coarse point boxes. The
   exact family and old width tapes stay unchanged. All36 controls then pass;
   after two independent source-backed controls, the final38-control run passes
   in both runtimes. Exact quantile-boundary membership remains conservative.

The complete frozen study and independent audit pass on their first attempts.
An auxiliary raw mutation receipt later overstates execution in one metadata
flag: the full auditor is invoked for each mutation, but it short-circuits
when a refusal is already proved. The accepted1.0.1 metadata successor retains
every scientific refusal and the exact raw receipt/checker hash, replacing that
flag with the explicit invocation/cache/fail-fast semantics. It does not rerun
or reinterpret the scientific matrix. The original receipt remains readable.

Relevant records: [initial controls](finite-wall-development-01.json),
[initial test](finite-wall-development-01-test.py.txt),
[source-backed refusal](finite-wall-development-03.json),
[initial kernel](finite-wall-development-03-kernel.py.txt),
[final controls](finite-wall-development-06.json),
[raw mutation receipt](finite-wall-negative.json) and
[accepted metadata successor](finite-wall-negative-v1.0.1.json).
