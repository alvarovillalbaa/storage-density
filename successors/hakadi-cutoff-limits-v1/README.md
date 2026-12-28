# One-sided work at the Hakadi cutoff

The [continuous study](../hakadi-continuous-cutoff-v1/README.md) brackets
the largest common derating for the witnessed TalTech dispatch. This
successor tests whether a native voltage sample inside each bracket
sets the exact supremum. The sole candidate, if present, is a recorded
100 µV voltage level shifted by the 25 mV upper cutoff offset.

Work at equality integrates to the first sample at or below the
effective threshold, interpolating the final interval. Its left limit
instead uses the first sample strictly below that threshold and
interpolates to the threshold itself. The power requirement fixes an
exact retained fraction at the candidate. A greater left-limit work
than demand and a smaller equality work prove a supremum that cannot be
attained. Work is nonincreasing with cutoff, so testing higher cutoffs
cannot repair the loss at equality. Two independent integrations check
the condition at each rate.
