"""All-rate monotone ratio covers and an explicit global dual repair."""
from fractions import Fraction as F
from functools import lru_cache
import heapq


def rounded(lo,hi,bits):
    s=1<<bits
    return F((lo*s).__floor__(),s),F((hi*s).__ceil__(),s)


@lru_cache(maxsize=131072)
def expminus(x):
    x=F(x)
    if x<0:raise ValueError('nonnegative exponential argument')
    if not x:return F(1),F(1)
    if x>=64:return F(0),F(1,1<<64)
    y=x;n=0
    while y>F(1,8):y/=2;n+=1
    term=total=F(1)
    for i in range(1,25):term*=-y/i;total+=term
    next_term=term*(-y)/25
    lo,hi=rounded(min(total,total+next_term),max(total,total+next_term),96)
    for _ in range(n):lo,hi=rounded(lo*lo,hi*hi,96)
    return max(F(0),lo),min(F(1),hi)


@lru_cache(maxsize=131072)
def ratio(a,x):
    a=F(a)
    if not 0<=a<=1:raise ValueError('normalized source time')
    if a==0:return F(1),F(1)
    if a==1 or x is None:return F(0),F(0)
    x=F(x)
    if not x:return 1-a,1-a
    first,last=expminus(a*x),expminus(x)
    if last[1]>=1:raise ValueError('ratio denominator unresolved')
    lo=max(F(0),(first[0]-last[1])/(1-last[0]));hi=min(F(1),(first[1]-last[0])/(1-last[1]))
    return rounded(lo,hi,64)


def point(weights,alphas,x):
    low=high=F(0)
    for i,q in weights:
        a,b=ratio(alphas[i],x)
        low+=q*(a if q>=0 else b);high+=q*(b if q>=0 else a)
    return low,high


def cell_upper(weights,alphas,left,right):
    return sum(q*(ratio(alphas[i],left)[1] if q>=0 else ratio(alphas[i],right)[0]) for i,q in weights)


def endpoints(p):
    c=p['cover'];n=c['subdivisions_per_octave']
    values=[F(0)]+[F(2)**k*(1+F(j,n)) for k in range(c['octave_first'],c['octave_last_exclusive']) for j in range(n)]
    return values+[F(2)**c['octave_last_exclusive'],None]


def cover(weights,alphas,p):
    if not weights:return {'breakpoints_x':[F(0),None],'B_upper':F(0),'nonnegative_max_lower':F(0),'lower_witness':{'kind':'ZERO_FLOOR','x':None},'B_gap':F(0),'status':'EXACT_EMPTY_DUAL','leaves':1}
    points=endpoints(p);heap=[];witness={'kind':'ZERO_FLOOR','x':None};lower=F(0)
    def visit(x):
        nonlocal lower,witness
        value=point(weights,alphas,x)[0]
        if value>lower:lower=value;witness={'kind':'POINT','x':x}
    for x in points:visit(x)
    for left,right in zip(points,points[1:]):heapq.heappush(heap,(-cell_upper(weights,alphas,left,right),left,right))
    maximum=p['cover']['maximum_leaves_per_nonempty_seed'];target=F(p['cover']['nonnegative_B_gap_target'])
    while True:
        B=rounded(max(F(0),-heap[0][0]),max(F(0),-heap[0][0]),40)[1]
        if B-lower<=target or len(heap)>=maximum:break
        negative,left,right=heapq.heappop(heap);mid=left*2 if right is None else (left+right)/2
        visit(mid)
        for a,b in [(left,mid),(mid,right)]:heapq.heappush(heap,(-cell_upper(weights,alphas,a,b),a,b))
    leaves=sorted(heap,key=lambda item:item[1]);breaks=[r[1] for r in leaves]+[None]
    return {'breakpoints_x':breaks,'B_upper':B,'nonnegative_max_lower':lower,'lower_witness':witness,'B_gap':B-lower,
            'status':'RESOLVED_REPAIR_GAP' if B-lower<=target else 'COVER_GAP_OPEN_VALID_UPPER','leaves':len(heap)}


def repair(weights,B,n):
    q={i:v for i,v in weights};q[0]=q.get(0,F(0))-B;q[n-1]=q.get(n-1,F(0))+B
    return [[i,v/(1+2*B)] for i,v in sorted(q.items()) if v]
