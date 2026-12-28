# Sensitivity of Hakadi work loss to initial-charge alignment

Retain the [continuous cutoff comparison](../hakadi-sodium-coupled-cutoff-v1/README.md)
and its adjacent-sample stop brackets. Test whether unmatched
initial extracted-charge coordinates could change the 1C–2C
work ordering or which contribution dominates. Discard an initial
prefix from one trace, in either direction, by up to the registered
charge allowance. Work before the new origin is removed from the
comparison. The original transition rate, measured voltage and
stop brackets are retained. The shifted origin tests a possible
alignment of logged charge, within the observed traces.
[CC0 experimental logs](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

For discard charges $s_1,s_2$, define $A_i(x)=W_i(s_i+x)-W_i(s_i)$,
$l_i=q_i-s_i$, and $m=\min(l_1,l_2)$. Total loss is
$L=A_1(l_1)-A_2(l_2)$ and the dominance margin is
$D=L-2[A_1(m)-A_2(m)]$. Because $W_i'(q)=V_i(q)>0$, increasing
$q_1$ or $s_2$ increases $L$ while increasing $q_2$ or $s_1$
decreases it. For $D$ the corresponding derivative signs follow
from the two matched-length branches. For example, the derivative
with respect to $s_1$ is $V_1(s_1)-2V_1(s_1+l_2)$ when $l_1>l_2$
and $V_1(s_1)-2V_2(s_2+l_1)$ when $l_1<l_2$. Check that twice the
lowest admitted voltage exceeds the highest across both traces of
each pair. The two branches agree at the seam. Thus the worst
case for both outcomes discards the maximum slow-trace prefix,
uses the smallest slow stop charge and the greatest fast stop
charge, and evaluates the admitted cutoff combinations.

Test five charge allowances over the continuous 2.05–3.2 V domain,
with one shared or two independent cutoff shifts of ±25 mV. Recorded
first stops are constant on each left-closed, right-open native
100 µV interval. Verify the top endpoint separately. At the five
previous checkpoints, bracket the first alignment allowance where
each guarantee can fail within 1 µAh. Preserve explicit failure
witnesses in the same admitted stop brackets, and preserve upper
censoring if the guarantee holds through 100 mAh.

These bounds describe the observed terminal curves under an authored
horizontal alignment and cutoff sensitivity. The records leave actual
initial SOC, calibrated current error, electrochemical mechanisms,
controlled cold behavior and transfer to packs open.

Run `run_alignment.py seal`, `capture` or `replay`, with the externally
recorded freeze and result pins. Run `audit_alignment.py` with both
pins for independent Simpson integration and exact inversion.
