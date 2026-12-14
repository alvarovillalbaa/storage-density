# EN-02 GITT active-pulse fit

This stage compares affine voltage in elapsed time with affine voltage in its square root, on the active segments of all five [accepted current-voltage records](../gitt-recovery-v1/README.md). It uses an authored bracket for the unobserved threshold crossing and retains four windows per pulse. The [protocol](protocol.json) gives the source-clock rules, budgets and complete cohort. The [derivation](reference.md) gives signed source triple certificates and primal fits.

The [local freeze](freeze.json) follows the current and time inventory and precedes the full voltage comparison. The [study](results/study.json) contains every window and interval verdict. The [audit](results/audit.json) reconstructs the same windows, verifies every point in the upper fits, and proves the lower bounds across complete onset brackets. No measured parameter or hardware limit is admitted.
