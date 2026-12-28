"""Directed Decimal intervals and two-variable second-order interval jets."""
from decimal import Context,Decimal as D,ROUND_FLOOR,ROUND_CEILING,ROUND_HALF_EVEN
from fractions import Fraction as F

PRECISION=64
LOW=Context(prec=PRECISION,rounding=ROUND_FLOOR)
HIGH=Context(prec=PRECISION,rounding=ROUND_CEILING)
NEAR=Context(prec=PRECISION,rounding=ROUND_HALF_EVEN)


def exact_decimal(x):
    if isinstance(x,float):raise TypeError('binary floats forbidden')
    return x if isinstance(x,D) else D(str(x))


class I:
    __slots__=('lo','hi')
    def __init__(self,lo,hi=None):
        if isinstance(lo,I):self.lo,self.hi=lo.lo,lo.hi;return
        if isinstance(lo,F) and hi is None:
            self.lo=LOW.divide(D(lo.numerator),D(lo.denominator));self.hi=HIGH.divide(D(lo.numerator),D(lo.denominator));return
        self.lo=exact_decimal(lo);self.hi=self.lo if hi is None else exact_decimal(hi)
        if not self.lo.is_finite() or not self.hi.is_finite() or self.lo>self.hi:raise ValueError('finite ordered interval required')
    def __add__(self,b):
        if isinstance(b,J):return NotImplemented
        b=I(b);return I(LOW.add(self.lo,b.lo),HIGH.add(self.hi,b.hi))
    __radd__=__add__
    def __neg__(self):return I(self.hi.copy_negate(),self.lo.copy_negate())
    def __sub__(self,b):
        if isinstance(b,J):return NotImplemented
        return self+-I(b)
    def __rsub__(self,b):return I(b)+-self
    def __mul__(self,b):
        if isinstance(b,J):return NotImplemented
        b=I(b);pairs=[(x,y) for x in (self.lo,self.hi) for y in (b.lo,b.hi)]
        return I(min(LOW.multiply(x,y) for x,y in pairs),max(HIGH.multiply(x,y) for x,y in pairs))
    __rmul__=__mul__
    def reciprocal(self):
        if self.lo<=0<=self.hi:raise ValueError('reciprocal crosses zero')
        return I(LOW.divide(D(1),self.hi),HIGH.divide(D(1),self.lo))
    def __truediv__(self,b):
        if isinstance(b,J):return NotImplemented
        return self*I(b).reciprocal()
    def __rtruediv__(self,b):return I(b)*self.reciprocal()
    def square(self):
        lo=D(0) if self.lo<=0<=self.hi else min(LOW.multiply(x,x) for x in (self.lo,self.hi))
        return I(lo,max(HIGH.multiply(x,x) for x in (self.lo,self.hi)))
    def __pow__(self,n):
        if n==0:return I(1)
        if n==1:return self
        if n==2:return self.square()
        if n==3:return self.square()*self
        raise ValueError('only small nonnegative integer powers')
    def ln(self):
        if self.lo<=0:raise ValueError('logarithm requires positive interval')
        return I(NEAR.next_minus(NEAR.ln(self.lo)),NEAR.next_plus(NEAR.ln(self.hi)))
    def exp(self):return I(NEAR.next_minus(NEAR.exp(self.lo)),NEAR.next_plus(NEAR.exp(self.hi)))
    def sqrt(self):
        if self.lo<0:raise ValueError('sqrt requires nonnegative interval')
        return I(D(0) if self.lo==0 else NEAR.next_minus(NEAR.sqrt(self.lo)),NEAR.next_plus(NEAR.sqrt(self.hi)))
    def maxabs(self):return max(self.lo.copy_abs(),self.hi.copy_abs())
    def saved(self):return [str(self.lo),str(self.hi)]


class J:
    __slots__=('v','g','h')
    def __init__(self,v,g=None,h=None):
        self.v=I(v);self.g=[I(0),I(0)] if g is None else g;self.h=[[I(0),I(0)],[I(0),I(0)]] if h is None else h
    @staticmethod
    def variable(value,j):
        g=[I(0),I(0)];g[j]=I(1);return J(value,g)
    def __add__(self,b):
        b=jet(b);return J(self.v+b.v,[a+c for a,c in zip(self.g,b.g)],[[self.h[i][j]+b.h[i][j] for j in range(2)] for i in range(2)])
    __radd__=__add__
    def __neg__(self):return J(-self.v,[-v for v in self.g],[[-v for v in row] for row in self.h])
    def __sub__(self,b):return self+-jet(b)
    def __rsub__(self,b):return jet(b)+-self
    def __mul__(self,b):
        b=jet(b);return J(self.v*b.v,[self.g[i]*b.v+b.g[i]*self.v for i in range(2)],[[self.h[i][j]*b.v+self.g[i]*b.g[j]+b.g[i]*self.g[j]+self.v*b.h[i][j] for j in range(2)] for i in range(2)])
    __rmul__=__mul__
    def unary(self,value,first,second):return J(value,[first*v for v in self.g],[[first*self.h[i][j]+second*self.g[i]*self.g[j] for j in range(2)] for i in range(2)])
    def reciprocal(self):
        v=self.v.reciprocal();return self.unary(v,-v.square(),2*v**3)
    def __truediv__(self,b):return self*jet(b).reciprocal()
    def __rtruediv__(self,b):return jet(b)*self.reciprocal()
    def __pow__(self,n):
        if n==2:return self.unary(self.v.square(),2*self.v,I(2))
        if n==1:return self
        if n==0:return J(1)
        raise ValueError('jet integer power unsupported')
    def ln(self):return self.unary(self.v.ln(),self.v.reciprocal(),-self.v.reciprocal().square())
    def exp(self):
        v=self.v.exp();return self.unary(v,v,v)


def jet(x):return x if isinstance(x,J) else J(x)


def entropy(x):
    """Convex entropy range,including exact endpoint limits."""
    x=I(x)
    if x.lo<0 or x.hi>1:raise ValueError('unit composition interval required')
    def point(q):
        q=I(q)
        if q.lo in (0,1):return I(0)
        return q*q.ln()+(1-q)*(1-q).ln()
    a,b=point(x.lo),point(x.hi)
    center=point(D('.5')) if x.lo<=D('.5')<=x.hi else (a if a.lo<b.lo else b)
    return I(center.lo,max(a.hi,b.hi))
