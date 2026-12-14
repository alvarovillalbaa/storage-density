# GITT current-interruption preparation

Version: `en02/gitt-step-preparation/1.0.0` (2026-11-20).

This stage prepares a source-index comparison of recorded voltage/current
recovery ratios at 0, 1, 10 and 60 seconds after the first recorded rest point.
The [protocol](protocol.json) fixes current thresholds, missing-window handling,
source-order chronology and signed ratios. It does not fit a battery parameter.

**Measured analysis is refused.** The complete electrical cohort requires five
compressed members totaling 4,838,334 bytes. Their local headers and NPY schemas
were read; none of the complete member bodies was acquired. Five body requests
failed in DNS, and the network-enabled probe was rejected before execution by
the sandbox permission policy. There are zero decoded measured rows. The
[failure record](member-failures.json) preserves this boundary. No repeat request
or partial-cohort substitution is authorized by that record.

The [source reference](reference.md) separates the NMC candidate from the
deferred four-rate LFP candidate, documents rights and names the remaining
metrology/identity gaps. The author notebook was read as documentation and never
executed. The new [data interpreter](data_only_npy.py) accepts a narrow explicit
opcode vocabulary and calls no source functions, pickle loader or NumPy code.
Its controls use invented binary fixtures. Compatibility with the complete
source serialization remains unverified.

An [analytic counterexample](sampling-limit.md) explains why a finite-delay
ratio cannot automatically be called ohmic R0. Two positive one-RC parameter
sets and different unobserved switch times produce identical recorded I/V
pairs. This is an authored mathematical example, with no empirical parameter
recovery or claim that every GITT model is unidentifiable.

The [preparation report](results/preparation.json) is frozen and exactly replayed;
the [owner verification](../../docs/results/2026/11-20/gitt-step-verification.json)
records checks and preservation. A future recovery needs a versioned acquisition
and admission, while retaining this first refusal and all earlier EN02 science.
No native or downstream model is admitted. No source export/fresh install was
performed under the failed Storage Guard reserve.

Reproduction uses an existing standard-library Python and the exact freeze pin
recorded in the owner verification:

```sh
python3 -B -m unittest discover -s successors/gitt-step-v1/tests/unit
python3 -B successors/gitt-step-v1/preparation.py replay --freeze-sha256 FREEZE_SHA256 --report-sha256 REPORT_SHA256
```

No network request is made by either command. Source files and failed transport
headers remain local evidence; one earlier archive response contains an expired
signed redirect and must not be copied into publication or a Git commit.
