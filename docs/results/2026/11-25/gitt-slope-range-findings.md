# Which GITT voltage slopes fit the measured windows?

This study projects all shared slopes compatible with the original 73
decisions on one 1 Ah NMC811/graphite full cell. It retains the recorded
voltage samples, the midpoint clocks, the residual allowances, and the
three prior-pulse amplitude families. The projected quantity is the
positive magnitude of the shared negative voltage slope against square
root of time. [Source measurements](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Method](../../../../successors/gitt-slope-range-v1/README.md)

Each decision is evaluated with the previously verified upper endpoint
of its minimum peak decline rate and with the peak-rate cap removed.
Both policies keep the active voltage term nonincreasing and its value
constant in recovery. The peak-rate limit comes from the same windows
used for projection. The comparison shows how closely that modeling
choice constrains the fitted slope.

## Results

Removing the peak-rate cap widens **all 219 slope intervals**. In each
case the attainable uncapped width is at least 12.34 times the capped
outer width. The median widths below use the 39 decisions with the
strictest registered voltage residual, 0.5 mV per sample.

| Prior-pulse amplitude relative to the target pulse | Median width with cap (µV/√s) | Median width without cap (µV/√s) |
| --- | ---: | ---: |
| Zero | 2.383 | 584.095 |
| Equal to target | 1.436 | 485.923 |
| Common ratio from zero to two | 2.383 | 1,013.510 |

At their respective caps, the zero-history and equal-history ranges
are disjoint in all 73 decisions. Those two histories use different
rate caps in every comparison. With the cap removed, eight pairs
remain disjoint and the other 65 have overlapping attainable intervals.

The zero-history and common-ratio families have exactly the same reported
inner and outer bounds at their shared rate caps in all 73 decisions.
Without a cap, the common-ratio family reaches smaller slopes than zero
history in every decision. Each projected set is conditional on its
history family and peak-rate policy.

Finite rates already suffice to attain the wider inner intervals. In
the 39 common-ratio cases at 0.5 mV, take the larger of each pair of
uncapped endpoint witnesses' peak rates. The increases over the original
caps, multiplied by 20 s for comparison, range from 0.874 to 7.794 mV
and have a median of 3.082 mV. These are sufficient increases for the
recorded witnesses. The 20 s product expresses a rate on a voltage
scale.

## Verification and scope

The inner interval is attainable throughout, by convexity. Each outward
endpoint has a rational certificate combining at most two measured or
domain inequalities. Separate arithmetic reconstructs the supporting
rows and checks the voltage feasibility of the inner endpoints by
propagating time-domain offset intervals. The audit checks 876 outer
endpoints, 876 inner endpoints and 63,072 sample constraints. The
largest numerical endpoint gap is below 0.001 µV/√s.

The study reuses measurements from one full cell. Chemical diffusivity,
the physical source of the active decline, and transfer to other cells
and installed storage systems remain open.
[Exact study](../../../../successors/gitt-slope-range-v1/results/study.json) ·
[Independent audit](../../../../successors/gitt-slope-range-v1/results/audit.json) ·
[Owner verification](gitt-slope-range-verification.json)
