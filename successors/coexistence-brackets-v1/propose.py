"""Search finite profiles and freeze rational proposals for later certification."""
from fractions import Fraction as Q
from math import fsum, log, pi

import record

SCALE = 10**10


def entropy(x):
    return x*log(x) if x else 0.0


def bulk(w, c):
    return entropy(c)+entropy(1-c)+w*c*(1-c)


def averaged_entropy(a, b):
    mid = (a+b)/2
    if not mid or a == b:
        return entropy(mid)
    z = (b-a)/(2*mid)
    if abs(z) <= 0.125:
        return entropy(mid)+mid*sum(z**n/(n*(n-1)*(n+1)) for n in range(2,14,2))
    primitive_a = a*entropy(a)/2-a*a/4
    primitive_b = b*entropy(b)/2-b*b/4
    return (primitive_b-primitive_a)/(b-a)


def average(w, l, h):
    product = (l+h)/2-(l*l+l*h+h*h)/3
    return fsum((averaged_entropy(l,h),averaged_entropy(1-h,1-l),w*product))


def ramp(w, m, l, h):
    high_mass = (m-l)/(h-l)
    width_cap = 2*min(high_mass,1-high_mass)
    plateau = (1-high_mass)*bulk(w,l)+high_mass*bulk(w,h)
    saving = bulk(w,m)-plateau
    excess = average(w,l,h)-(bulk(w,l)+bulk(w,h))/2
    width = width_cap if excess <= 0 else min(width_cap,max(0,saving/(2*excess)))
    return 2*pi*pi*(saving-excess*width)*width/(h-l)**2, width, high_mass


def trial_ramp(w, m):
    low_ceiling, high_floor = 1e-8, 1-1e-8
    best, lower, upper = max((ramp(w,m,l,h)[0],l,h)
                             for i in range(1,65) for j in range(1,65)
                             for l,h in [(max(low_ceiling,m*(1-i/64)),min(high_floor,m+(1-m)*j/64))])
    for k in range(6,22):
        for _ in range(4):
            candidate = (best, lower, upper)
            for dl in (-1,0,1):
                for dh in (-1,0,1):
                    l,h = lower+dl*m*2**-k,upper+dh*(1-m)*2**-k
                    if low_ceiling <= l < m < h <= high_floor:
                        value = ramp(w,m,l,h)[0]
                        if value > candidate[0]:
                            candidate = (value,l,h)
            if candidate[0] == best:
                break
            best, lower, upper = candidate
    _, width, mass = ramp(w,m,lower,upper)
    record.need(best > 0 and width > 0, 'positive floating ramp proposal')
    return lower, upper, 1-mass-width/2, width


def profile_seed(w, m):
    l,h,start,width = trial_ramp(w,m)
    end = start+width
    raw = [j*start/4 for j in range(4)] + [start+j*width/16 for j in range(17)]
    raw += [end+j*(1-end)/4 for j in range(1,5)]
    mesh = sorted(set(round(v*SCALE) for v in raw))
    delta = [(b-a)/SCALE for a,b in zip(mesh,mesh[1:])]
    weights = [delta[0]/2, *((a+b)/2 for a,b in zip(delta,delta[1:])),delta[-1]/2]
    samples = [l+(h-l)*max(0,min(1,(v/SCALE-start)/width)) for v in mesh]
    difference = fsum(x*t for x,t in zip(samples,weights,strict=True))-m
    return mesh, delta, weights, [x-difference for x in samples]


def score(w, m, mesh_widths, values):
    if min(values) <= 0 or max(values) >= 1:
        return float('-inf')
    pairs = list(zip(values,values[1:]))
    integral = fsum(h*(average(w,a,b)-bulk(w,m)) for (a,b),h in zip(pairs,mesh_widths,strict=True))
    gradient = fsum((a-b)**2/h for (a,b),h in zip(pairs,mesh_widths,strict=True))
    return -2*pi*pi*integral/gradient if gradient else float('-inf')


def proposal(w, mean):
    m = float(mean)
    mesh, widths, weights, values = profile_seed(w,m)
    best = score(w,m,widths,values)
    seed = best
    for k in range(5,23):
        for _ in range(6):
            improved = False
            for j,weight in enumerate(weights):
                for displacement in (2**-k,-2**-k):
                    trial = [v-displacement*weight for v in values]
                    trial[j] += displacement
                    value = score(w,m,widths,trial)
                    if value > best:
                        values, best, improved = trial, value, True
            if not improved:
                break
    nodes = [Q(t,SCALE) for t in mesh]
    qs = [Q(round(t*SCALE),SCALE) for t in values]
    shift = sum((right-left)*(a+b)/2 for left,right,a,b in zip(nodes[:-1],nodes[1:],qs[:-1],qs[1:],strict=True))-mean
    corrected = [v-shift for v in qs]
    # Bring roundoff at the closed composition boundary into the admissible range.
    factor = min(Q(1),mean/(mean-min(corrected)) if min(corrected)<mean else Q(1),
                 (1-mean)/(max(corrected)-mean) if max(corrected)>mean else Q(1))
    corrected = [mean+factor*(v-mean) for v in corrected]
    return {'knots':[[str(t),str(c)] for t,c in zip(nodes,corrected,strict=True)],
            'exploratory_seed_estimate':format(seed,'.12g'), 'exploratory_optimized_estimate':format(best,'.12g')}


if __name__ == '__main__':
    p = record.load(record.HERE/'protocol.json')
    _,_,_,pairs = record.source(p)
    proposals = {}
    for lower,_ in pairs:
        key = lower['view_id']
        proposals[key] = proposal(float(Q(lower['w'])),Q(lower['mean']))
    record.write(record.HERE/'proposals.json',{'profiles':proposals,
                 'evidence_class':'floating search and exact mass adjustment before the rational evidence freeze'})
