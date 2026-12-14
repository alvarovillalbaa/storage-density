# Differential cutoff bias before the contribution order can change

Use the [coupled cutoff analysis](../hakadi-sodium-coupled-cutoff-v1/README.md)
at five registered nominal cutoffs. Keep each effective cutoff in its
±25 mV band. Let d be the maximum allowed difference between the
two effective cutoffs. Find the infimum of d at which some admitted
condition has charge-reach contribution less than or equal to the
voltage contribution. Distinguish a failure at the infimum from
failure only above it.

The coupled lower margin decreases with the low-current cutoff and
increases with the high-current cutoff. The first-stop rule gives
one constant margin on each product of adjacent threshold intervals.
For a given low-current interval's first voltage x, find the last
high-current interval with a nonpositive margin. If its upper end
is y, the closest separation has infimum max(0,x−y). The upper end
is excluded from that interval except at the final registered
endpoint. This determines whether failure is attained at the
infimum. The independent audit fixes the high-current cutoff and
searches for the first low-current interval instead.

The threshold concerns only differential effective cutoff bias
under the inherited adjacent-sample model. The individual cutoff
allowances, terminal work records and starting charge origins are
the same as in the coupled study.
