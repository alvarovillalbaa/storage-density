# A common voltage offset in consecutive GITT readings

The [sparse-reading analysis](../../docs/results/2026/12-02/yuan-gitt-sparse-reading-findings.md)
recovered six shape exclusions by allowing up to two arbitrary readings. Here
every reading retains its ±1 mV allowance. We subtract a common signed offset
from a single block of one or two consecutive readings and bound the smallest
absolute offset compatible with the original monotone-concave recovery model.
The dataset is the same [Yuan and Stein release](https://zenodo.org/records/17201475).

A lower reading bound at an earlier time also bounds any later time from
below. Concavity places the fitted voltage above every chord between two such
lower bounds. Where one chord exceeds an upper reading bound, its violation
gives an affine inequality in the proposed block offset. Intersect each such
inequality with the current offset interval. The next candidate is the point
of that interval closest to zero. A compatible curve at that candidate proves
the minimum absolute offset for its block. An empty interval proves that no
shared offset can work. All cuts and fit comparisons use rational arithmetic.

The search screens with the complete first minute, then checks the dense
two-hour prefix. Each original exclusion is already present in the first
minute, so later blocks cannot repair it. The aligned two-sample block
crossing second 60 is included. Every location and alternative minimum is
retained. The three-hour observation enters only after fitting. Forecast ranges
are conditional on each fitted minimum and do not account for uncertainty
among larger offsets. This retrospective test measures consistency with a
shape and a particular error model. It does not identify a cycler fault or
establish equilibrium voltage, diffusion parameters or chemistry rankings.
