# Global energy lower bounds for the closed regular-solution model

Last updated: 2026-11-19

This successor bounds the full mean-half variational minimum and the possible
excess energy of all19 [parent fundamental profiles](../stationary-branch-v1/README.md).
It retains23 parent family refusals. The [protocol](protocol.json) and
[derivation](reference.md) explain the continuous-to-block lower bound,closed
composition bins,inventory relaxation and integer Bellman recursion.

Three registered resolutions produce57 rows. A separate Monge min-convolution
rebuilds the coefficients and every reachable integer state without importing
the primary parabola-envelope algorithm. The [source binding](source-binding.json)
and [freeze](freeze.json) precede the first complete matrix. See the
[first report](results/study.json), [audit](results/audit.json) and
[findings](../../docs/results/2026/11-19/global-energy-findings.md).

```sh
python3 -B -m unittest discover -s successors/global-energy-v1/tests/unit
python3 -B successors/global-energy-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/global-energy-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Lower bounds apply to all H1 fields with composition in[0,1] and mean1/2,
conditional on the written inequalities and accepted parent b enclosures.
They do not identify an exact global minimizer,finite-domain phase diagram,
physical material,voltage,device energy or pack/aircraft response. Parent
code,first outcomes,numerical indeterminacies and measured-model failures stay
unchanged. Replays verify this numerical/theoretical implementation;formal
proof checking and physical validation remain separate.
