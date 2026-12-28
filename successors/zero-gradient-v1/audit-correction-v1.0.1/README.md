# Audit correction 1.0.1: exact symmetric phase fraction

The [first audit refusal](../results/audit.json) remains a failure. The primary
[study](../results/study.json), all frozen code and numerical outcomes are unchanged.
At mean exactly 1/2, the true lever fraction (1−a−m)/(1−2a) is exactly 1/2.
The original auditor divided two rounded Decimal80 values and obtained an extra
last-place unit for w=4, incorrectly rejecting the singleton rational source box.

This correction hashes the original audit source, verifies one exact insertion
site, and executes the original verifier with the analytic singleton identity
inserted at that site. It creates no source copy, changes no arithmetic tolerance
and preserves every other check. The new freeze and [accepted audit](results/audit.json)
are separate. The matrix was already exposed, so this is a correction/replay,
without new holdout or independent physical confirmation.

Use the correction freeze plus original freeze/study pins for capture/replay.
The [owner findings](../../../docs/results/2026/11-20/zero-gradient-findings.md)
and [verification](../../../docs/results/2026/11-20/zero-gradient-verification.json)
bind the complete accepted route and the preserved failed route.
