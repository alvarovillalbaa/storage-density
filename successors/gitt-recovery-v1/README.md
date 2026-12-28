# Complete-cohort GITT electrical recovery

This registered successor attempts the complete five electrical members of
DOI10.17632/98thdkgp8z.1 under the [protocol](protocol.json). The original
preparation, acquisition failures, refusal and authored counterexamples remain
unchanged. The complete cohort is required before reporting measured pairs.

The [source and interpretation](reference.md) preserve the boundary between
recorded finite-delay ratios and physical resistance/RCidentification. No source
notebook or arbitrary unpickling runs. The pinned data-only decoder and sampling
rules are reused; a separate Decimal/index audit shares the decoder explicitly.
Source time/current/voltage values are carried losslessly as binary64 hex text
in a deterministic gzip, alongside every supported/refused offset slot.

After first capture, run `python3 -B study.py --check` and
`python3 -B audit.py --check`. Both are offline. Results remain source-dependent,
with no independent specimen validation,chemistry ranking,native/consumer
admission,thermal model,hardware action or recovered-laptop merge.
