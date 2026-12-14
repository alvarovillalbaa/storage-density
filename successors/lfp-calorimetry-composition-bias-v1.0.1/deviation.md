# First independent audit and correction

The first isolated run reproduced the captured v1 result. Its independent
audit stopped with `ValueError: same complete four-law roster` because
the adapter passed the full predecessor result to the checker, which
expected the four-law mapping inside its `inputs` field. The initial result
and all frozen inputs are retained.

This successor passes the nested mapping to the same numerical audit.
It additionally checks the derivative signs supporting the explanation
of the same gain limits across allocations. Capture and replay require
exact equality to the first result for the scientific fields. This is
a correction of the audit for an inspected result.

[Original freeze](../lfp-calorimetry-composition-bias-v1/freeze.json) ·
[Original first outcome](../lfp-calorimetry-composition-bias-v1/results/study.json)
