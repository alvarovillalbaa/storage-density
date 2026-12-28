"""Exact rational closed intervals;no floating conversion or rounding."""
from fractions import Fraction as F

def scalar(value):
    if type(value) not in (str,int,F):raise TypeError('exact string,integer or Fraction required')
    return F(value)

class B:
    def __init__(self,lo,hi=None):
        self.lo=scalar(lo);self.hi=scalar(lo if hi is None else hi)
        if self.lo>self.hi:raise ValueError('ordered interval required')
    def __add__(self,other):
        other=other if isinstance(other,B) else B(other);return B(self.lo+other.lo,self.hi+other.hi)
    __radd__=__add__
    def __neg__(self):return B(-self.hi,-self.lo)
    def __sub__(self,other):return self+-other if isinstance(other,B) else self+-B(other)
    def __rsub__(self,other):return B(other)+-self
    def __mul__(self,other):
        other=other if isinstance(other,B) else B(other);ends=[a*b for a in [self.lo,self.hi] for b in [other.lo,other.hi]];return B(min(ends),max(ends))
    __rmul__=__mul__
    def __truediv__(self,other):
        other=other if isinstance(other,B) else B(other)
        if other.lo<=0<=other.hi:raise ValueError('division through zero')
        return self*B(1/other.hi,1/other.lo)
    def __rtruediv__(self,other):return B(other)/self
    def dump(self):return [str(self.lo),str(self.hi)]

def water_status(box):
    if box.hi<0:return 'NO_ADMISSIBLE_WATER_PRESSURE'
    if box.lo>=0:return 'ADMISSIBLE_FOR_ALL_ENCLOSED_COMPOSITIONS'
    return 'COMPOSITION_BOX_STRADDLES_ZERO_WATER_PRESSURE'
