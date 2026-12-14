"""Exact rational outer interval primitives for the primary only."""
from fractions import Fraction as Q
def point(x):return Q(x),Q(x)
def rounded(a,bits=128):
    scale=2**bits;lo=a[0]*scale;hi=a[1]*scale
    return Q(lo.numerator//lo.denominator,scale),Q(-((-hi.numerator)//hi.denominator),scale)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[1],-a[0]
def sub(a,b):return add(a,neg(b))
def mul(a,b):
    values=[x*y for x in a for y in b];return min(values),max(values)
def div(a,b):
    assert not b[0]<=0<=b[1];return mul(a,(1/b[1],1/b[0]))
def scale(q,a):return mul(point(q),a)
def power(a,n):
    assert isinstance(n,int) and n>=0
    values=[a[0]**n,a[1]**n]
    if n and n%2==0 and a[0]<=0<=a[1]:values.append(Q(0))
    return min(values),max(values)
def total(values):
    out=point(0)
    for v in values:out=add(out,v)
    return out
