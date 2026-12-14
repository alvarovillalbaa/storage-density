# Exact arithmetic normalization correction

The first v1.0.0 capture stopped at its integer-domain assertion:some source
voltages have six printed decimal places,so10000units/V cannot represent
every token exactly. No first study or table body was emitted. The original
freeze,code and [failed execution](../../../../../docs/results/2026/11-20/quartet-moment-first.json)
remain unchanged. Partial computation had occurred;this is not an unexposed
confirmatory rerun.

Version1.0.1 changes only that scale to1000000units/V,the exact LCM of10000
and all source voltage denominators. Its wrappers execute the original frozen
study and independent audit with versioned inputs and output paths. Source
tokens,times,voltage budgets,selection,theorems and both algorithms are
unchanged. No rounded value or missing quartet is introduced.
