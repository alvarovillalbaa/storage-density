"""First sustained threshold and voltage extrema in the charge coordinate."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q

from charge import CHARGE_DENOMINATOR, SCALE
from study import require


class Curve:
    def __init__(self, trace, at_work, bits):
        self.trace = trace
        self.work = at_work
        self.bits = bits
        self.best = []
        index = 0
        for i, (_,v,_) in enumerate(trace.points):
            if v < trace.points[index][1]:
                index = i
            self.best.append(index)

    def crossing(self, j, threshold):
        a = self.trace.points[j][1]
        b = self.trace.points[j+1][1]
        return self.trace.partial(j,(threshold-a)/(b-a))[0]

    def stop(self, level, increment):
        trace = self.trace
        threshold = level*SCALE
        j = trace.endpoint(threshold)
        require(j is not None and j>0,"effective threshold inside sample support")
        n = len(trace.points)-1
        while j<=n:
            hit = self.crossing(j-1,threshold)+increment
            while j<n and trace.points[j+1][1]<=threshold:
                if trace.charge[j] >= hit*CHARGE_DENOMINATOR:
                    return hit
                j += 1
            end = self.crossing(j,threshold) if j<n else trace.prefix_at(n)[0]
            if hit<=end:
                return hit
            j += 1
            while j<=n and trace.points[j][1]>threshold:
                j += 1
        raise ValueError("sustained stop censored in the archived trace")

    def volts(self, q):
        trace = self.trace
        number = q*CHARGE_DENOMINATOR
        j = bisect_left(trace.charge,number)
        require(0<=j<len(trace.charge) and q>=0,"voltage query in the charge domain")
        if trace.charge[j]==number:
            return (Q(trace.points[j][1],SCALE),)*2
        a,b = trace.points[j-1][1],trace.points[j][1]
        if a==b:
            return (Q(a,SCALE),)*2
        lo,hi = Q(0),Q(1)
        for _ in range(self.bits):
            mid = (lo+hi)/2
            value = trace.partial(j-1,mid)[0]
            if value==q:
                return ((a+(b-a)*mid)/SCALE,)*2
            if value<q:
                lo=mid
            else:
                hi=mid
        return tuple(sorted((a+(b-a)*f)/SCALE for f in (lo,hi)))

    def minimum(self,q):
        trace = self.trace
        i = bisect_right(trace.charge,q*CHARGE_DENOMINATOR)-1
        k = self.best[i]
        v = Q(trace.points[k][1],SCALE)
        end = self.volts(q)
        return min(v,end[0]),min(v,end[1]),q if end[1]<v else trace.prefix_at(k)[0]


def paired_voltage(curves, ends, shift):
    mins = [c.minimum(q) for c,q in zip(curves,ends)]
    lower = sum(r[0] for r in mins)
    preferred = [r[2] for r in mins]
    points = []
    for i in (0,1):
        j = 1-i
        x = min(preferred[i],ends[j]+shift)
        y = min(ends[j],x+shift,max(Q(0),x-shift,preferred[j]))
        pair = [x,y] if i==0 else [y,x]
        require(0<=pair[0]<=ends[0] and 0<=pair[1]<=ends[1] and abs(pair[0]-pair[1])<=shift,
                "admissible instantaneous series voltage witness")
        value = sum(c.volts(q)[1] for c,q in zip(curves,pair))
        points.append((value,pair))
    upper, witness = min(points)
    return (lower,upper),witness
