# RC sensitivity depends on the initial-state information contract

Version: `en02/rc-excitation/1.0.0`. Wider research goal: active.

This study reuses all 112 previously exposed B0025–B0028 current/time records:
65,352 source samples and 65,240 nonanchor samples. No voltage label, Capacity,
temperature or final-time normalization enters the new projection. Tau stays
100 s, with the inherited eight-segment charge family and frozen coefficient
packet. There is no new observed-voltage fit or error-score improvement claim.

The main result is a strong information-contract dependence in B0028. Allowing
one unknown initial polarization per record reduces its profiled RMS sensitivity
to Rp from 0.145441 to 0.007423 V/ohm, retaining only **5.10395%**. A declared
minus-ten-percent Rp alternative with nonnegative coefficients then differs
from the frozen model path by **0.0704433 mV RMS**, with compensating background
coefficients and initial-state values. This is model-to-model separation under
those input paths, not measured voltage accuracy or an identified resistance.

| Cell | Known-zero initial profile, V/ohm | Free initial profile, V/ohm | Retained sensitivity | Admitted signed cards, known/free |
| --- | ---: | ---: | ---: | ---: |
| B0025 | 0.384993 | 0.327941 | 0.851812 | 1/1 |
| B0026 | 0.468134 | 0.379117 | 0.809848 | 0/1 |
| B0027 | 0.327851 | 0.274821 | 0.838250 | 1/1 |
| B0028 | 0.145441 | 0.007423 | 0.051040 | 0/1 |

There are eight profile cases and sixteen signed ten-percent alternatives.
All sixteen unconstrained projections have model-to-model RMS differences below
the authored 10 mV budget, but ten cross a nonnegative coefficient boundary and
are denied as admitted witnesses. Only six are admitted: two known-initial and
four free-initial cards. Rejected directions do not rule out other constrained
alternatives; no constrained optimum is asserted. The budget is not a sensor
uncertainty interval or a population confidence statement.

The separate recordwise scalar diagnostic assumes all trend/ohmic coefficients
known. Allowing an initial state retains between 0.82547% and 76.27298% of that
conditional sensitivity across the 112 records. These scalar and whole-cell
profiles have different nuisance assumptions and must not be interchanged.
All 112 exact current/time fingerprints are distinct; that does not establish
independent physical cells, lots, campaigns, input uncertainty or noise samples.

## Why initial state matters

The [derivation](../../../../successors/rc-excitation-v1/reference.md) uses
`tau*z'=I-z`, zero-start z, and the anchor-preserving gain `g=1-exp(-t/tau)`.
Unknown initial polarization adds p0*g. Projecting each column onto the
orthogonal complement of g removes that nuisance. At constant current I0,
z=I0*g, so Rp is wholly confounded with p0 when other coefficients are known.
Remaining dynamic current variation supplies the conditional sensitivity.

The full profile additionally allows nine shared within-cell trend/ohmic
coefficients to compensate. Those shared values across an aging history are
a hypothetical family restriction, not established cell physics. Each record
has equal weight and each original nonanchor sample equal within-record weight.
No IID observation model, Fisher-information interpretation, measured parameter
confidence or physical calibration is supplied. Initial source level shifts
jointly with p0 to retain the same voltage anchor. Actual prehistory and initial
stored energy remain unidentified.

## Numerical evidence and retained limits

The [protocol](../../../../successors/rc-excitation-v1/protocol.json),
[source binding](../../../../successors/rc-excitation-v1/source-binding.json)
and freeze precede the first new calculation. All 106 producer bindings and
the old source/fit/evaluation outcomes remain unchanged. The
[study](../../../../successors/rc-excitation-v1/results/study.json) completes
112 scalar cases, eight profiles and all sixteen signed dispositions.

The [separate Decimal80 audit](../../../../successors/rc-excitation-v1/results/independent.json)
rebuilds the exponential/charge features, compares 717,640 feature/gain values,
376 projection coefficients/state directions and 464 scalar fields, reconstructs
all sixteen alternatives and leaves no witness sign unresolved. It uses
unscaled Gram/Gauss-Jordan calculations rather than the new primary QR kernel.
Source MATLAB decoding, written model/weighting and the frozen parameter packet
remain shared. This is numerical agreement, without a formal accumulated-error
enclosure or full physical-identifiability proof.

Eighteen T2 authored controls pass per Python 3.11/3.12 runtime. All four exact
study/audit replays reproduce the first accepted hashes. The current native
verifier also passes 25 unit tests, eight pilot and 816 main cases, all 816
Decimal accountings, 31 FND records and report/CLI readback. Its first invocation
omitted the sibling module path and failed before verification; that receipt
and the corrected invocation are both preserved, without installing anything.
The new five FND envelopes and fifteen in-memory tamper checks concern metadata
and raw-byte integrity, not the physical meaning of these parameters.

The [analysis](rc-excitation-analysis.json), [112-record CSV](rc-excitation-records.csv)
and [eight-profile CSV](rc-excitation-profiles.csv) retain complete denominators.
The [verification receipt](rc-excitation-verification.json) records runtime,
preservation and resource checks. There is no new OCV/SOC, tau, temperature,
chemical, pack, thermal or lifetime identification. Earlier voltage-model
accuracy failures are not explained away or promoted by this result.

## Additional-cell source remains pending

A fresh ordinary HEAD still fails DNS for the registered NASA S3 host. The
[access receipt](rc-excitation-source-access.json) preserves that failure and
the unchanged prospective registration. The
[official catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
still lists its battery archive, but catalog access does not verify the object's
ETag, transfer its raw package or inspect the new source README. No escalation,
alternate cell selection, new payload, numerical decode or scientific capture
of B0045–B0048 occurred. That independent prospective comparison remains pending.

Copied source export and fresh installation remain storage-gated. No dependency,
publication, infrastructure, hardware or recovered-laptop integration is added.
