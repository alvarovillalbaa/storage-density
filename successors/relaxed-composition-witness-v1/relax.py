"""Propose piecewise affine fields on a fixed spatial mesh."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from math import fsum, log, pi


def phi(x):
    return x*log(x) if x else 0.0


def potential(w, c):
    return phi(c)+phi(1-c)+w*c*(1-c)


def average_entropy(a,b):
    mid = (a+b)/2
    if a == b:
        return phi(mid)
    z = (b-a)/(2*mid)
    if abs(z) < 0.125:
        return phi(mid)+mid*fsum(z**j/(j*(j-1)*(j+1)) for j in range(2,16,2))
    return (b*phi(b)-a*phi(a))/(2*(b-a))-(a+b)/4


def average(w,a,b):
    return average_entropy(a,b)+average_entropy(1-a,1-b)+w*((a+b)/2-(a*a+a*b+b*b)/3)


def quotient(w, center, widths, values):
    segments = list(pairwise(values))
    J = fsum((b-a)**2/h for (a,b),h in zip(segments,widths,strict=True))
    D = fsum(h*(average(w,a,b)-center) for (a,b),h in zip(segments,widths,strict=True))
    return -2*pi*pi*D/J if J else float("-inf")


def ramp_seed(w,m,lo,hi):
    l,h,x = map(float,(lo,hi,m))
    share = (x-l)/(h-l)
    width_limit = 2*min(share,1-share)
    bulk = (1-share)*potential(w,l)+share*potential(w,h)
    extra = average(w,l,h)-(potential(w,l)+potential(w,h))/2
    width = width_limit if extra <= 0 else min(width_limit,max(0,potential(w,x)-bulk)/(2*extra))
    if width == 0:
        width = width_limit/2
    return width


def seeds(plan,w,m,original):
    yield "inherited", original
    units = plan["node_quantization"]
    lo = m*Q(plan["new_seed_low_fraction_of_mean"])
    for label in plan["new_seed_high_fractions"]:
        hi = m+(1-m)*Q(label)
        share = (m-lo)/(hi-lo)
        width = min(Q(round(units*ramp_seed(w,m,lo,hi)),units),2*min(share,1-share))
        start = 1-share-width/2
        end = start+width
        if width == 0:
            width = min(share,1-share)
            start,end = 1-share-width/2,1-share+width/2
        yield label, tuple(sorted({(Q(0),lo),(start,lo),(end,hi),(Q(1),hi)}))


def sample(knots, segments):
    xs = [x for x,_ in knots]
    points = sorted(set(xs)|{Q(i,segments) for i in range(segments+1)})
    values = []
    for x in points[:-1]:
        i = bisect_right(xs,x)-1
        (a,p),(b,q) = knots[i:i+2]
        values.append(float(((b-x)*p+(x-a)*q)/(b-a)))
    values.append(float(knots[-1][1]))
    return points,values


def solve(off, diag, rhs):
    pivot = list(diag)
    result = list(rhs)
    for i,c in enumerate(off):
        scale = c/pivot[i]
        pivot[i+1] -= scale*c
        result[i+1] -= scale*result[i]
    result[-1] /= pivot[-1]
    for i in range(len(off)-1,-1,-1):
        result[i] = (result[i]-off[i]*result[i+1])/pivot[i]
    return result


def direction(w, ratio, target, widths, mass, values):
    gradient = [0.0 for _ in values]
    diagonal = [4*v for v in mass]
    off = []
    for i,((a,b),h) in enumerate(zip(pairwise(values),widths,strict=True)):
        delta = b-a
        mid = (a+b)/2
        if abs(delta) < 1e-5*min(mid,1-mid):
            derivative = (log(mid/(1-mid))+w*(1-2*mid))/2
            curvature = (1/(mid*(1-mid))-2*w)*delta/12
            left,right = derivative-curvature,derivative+curvature
        else:
            mean = average(w,a,b)
            left = (mean-potential(w,a))/delta
            right = (potential(w,b)-mean)/delta
        stiffness = ratio/(pi*pi)*delta/h
        gradient[i] += h*left-stiffness
        gradient[i+1] += h*right+stiffness
        size = max(ratio,target/4)/(pi*pi*h)
        diagonal[i] += size
        diagonal[i+1] += size
        off.append(-size)
    update = solve(off,diagonal,[-x for x in gradient])
    normal = solve(off,diagonal,mass)
    multiplier = fsum(a*b for a,b in zip(mass,update,strict=True))/fsum(a*b for a,b in zip(mass,normal,strict=True))
    return [u-multiplier*n for u,n in zip(update,normal,strict=True)]


def rationalize(nodes,values,mean,units):
    rounded = [Q(round(x*units),units) for x in values]
    average = sum((b-a)*(p+q)/2 for (a,b),(p,q) in zip(pairwise(nodes),pairwise(rounded),strict=True))
    centered = [x-average+mean for x in rounded]
    low,high = min(centered),max(centered)
    factor = min(Q(1),mean/(mean-low) if low<mean else Q(1),(1-mean)/(high-mean) if high>mean else Q(1))
    return [(x,mean+factor*(c-mean)) for x,c in zip(nodes,centered,strict=True)]


def optimize(plan,w,m,target,seed):
    nodes,values = sample(seed,plan["uniform_mesh_segments"])
    widths = [float(b-a) for a,b in pairwise(nodes)]
    mass = [widths[0]/2,*((a+b)/2 for a,b in pairwise(widths)),widths[-1]/2]
    x,b = float(m),float(target)
    center = potential(w,x)
    ratio = quotient(w,center,widths,values)
    tol = float(Q(plan["ratio_improvement_tolerance"]))
    accepted = 0
    for _ in range(plan["maximum_relaxation_steps"]):
        update = direction(w,ratio,b,widths,mass,values)
        for i in range(plan["maximum_line_halvings"]+1):
            step = 2.0**-i
            trial = [v+step*d for v,d in zip(values,update,strict=True)]
            drift = fsum(s*v for s,v in zip(mass,trial,strict=True))-x
            trial = [v-drift for v in trial]
            if min(trial) <= 0 or max(trial) >= 1:
                continue
            candidate = quotient(w,center,widths,trial)
            if candidate > ratio+tol:
                ratio,values = candidate,trial
                accepted += 1
                break
        else:
            break
    return rationalize(nodes,values,m,plan["node_quantization"]),accepted
