"""Sharp Bernoulli entropy support and sufficient uniform-minimum regions."""
from fractions import Fraction as Q
from functools import lru_cache

@lru_cache(None)
def logarithm(x,terms=32):
    x=Q(x)
    if x<=0 or terms<1:raise ValueError('log domain')
    k=0
    while x<1:x*=2;k-=1
    while x>=2:x/=2;k+=1
    def series(y):
        z=(y-1)/(y+1);total=2*sum(z**(2*j+1)/Q(2*j+1) for j in range(terms))
        tail=2*z**(2*terms+1)/((2*terms+1)*(1-z*z));return total,total+tail
    a,b=series(x);lo,hi=series(Q(2))
    return (a+k*lo,b+k*hi) if k>=0 else (a+k*hi,b+k*lo)

@lru_cache(None)
def curvature(mean):
    m=min(Q(mean),1-Q(mean))
    if not 0<m<=Q(1,2):raise ValueError('mean domain')
    if m==Q(1,2):return Q(4),Q(4)
    return tuple(2*x/(1-2*m) for x in logarithm((1-m)/m))

def relative_entropy(c,m):
    c,m=Q(c),Q(m)
    if not 0<=c<=1 or not 0<m<1:raise ValueError('composition domain')
    lo=hi=Q(0)
    for a,b in [(c,m),(1-c,1-m)]:
        if a:
            x,y=logarithm(a/b);lo+=a*x;hi+=a*y
    return lo,hi

def support_probe(c,m):
    c,m=Q(c),Q(m);dlo,dhi=relative_entropy(c,m);klo,khi=curvature(m);square=(c-m)**2
    lo,hi=dlo-khi*square/2,dhi-klo*square/2
    equal=c==m or m!=Q(1,2) and c==1-m
    assert lo<=0<=hi if equal else lo>0
    return {'mean':str(m),'target':str(c),'gap_interval':[str(lo),str(hi)],'status':'EQUALITY_BY_IDENTITY' if equal else 'STRICT_POSITIVE_PROBE'}

@lru_cache(None)
def boundary(v,bisections=64):
    v=Q(v)
    if v<=4:return {'status':'ALL_MEANS_CERTIFIED','lower_boundary_interval':None,'upper_boundary_interval':None}
    if v>32 or bisections<1:raise ValueError('boundary resource domain')
    lo,hi=Q(0),Q(1,2)
    for _ in range(bisections):
        mid=(lo+hi)/2;a,b=curvature(mid)
        if a>=v:lo=mid
        elif b<=v:hi=mid
        else:raise ValueError('boundary sign unresolved')
    assert lo>0 and curvature(lo)[0]>=v and curvature(hi)[1]<=v
    return {'status':'SUFFICIENT_OUTER_MEAN_REGIONS','lower_boundary_interval':[str(lo),str(hi)],
            'upper_boundary_interval':[str(1-hi),str(1-lo)]}

def state(old):
    m,w,b=map(Q,[old['x'],old['w'],old['b']]);lo,hi=curvature(m);a,z=b+lo-2*w,b+hi-2*w
    status='UNIFORM_UNIQUE_GLOBAL_MINIMUM' if a>=0 else 'NOT_DETERMINED'
    assert hi-lo<Q(1,10**24)
    assert old['global_status']!='UNIFORM_UNIQUE_GLOBAL_MINIMUM' or status==old['global_status']
    assert status!='UNIFORM_UNIQUE_GLOBAL_MINIMUM' or Q(old['first_hessian'])>=0
    return {'case_id':old['case_id'],'profile_id':old['profile_id'],'w':str(w),'b':str(b),'mean':str(m),
        'parent_global_status':old['global_status'],'parent_linear_status':old['linear_status'],'first_hessian':old['first_hessian'],
        'support_margin_interval':[str(a),str(z)],'global_status':status,
        'new_uniform_minimum_certificate':status=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' and old['global_status']=='NOT_DETERMINED',
        'negative_margin_is_not_nonuniform_minimum':True}
