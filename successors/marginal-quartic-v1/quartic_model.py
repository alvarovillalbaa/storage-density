"""Exact normal form,finite two-mode trials and continuous zero-quartic loci."""
from fractions import Fraction as Q
from math import factorial,isqrt

def derivative(m,w,n):
    assert n>=2 and 0<m<1
    return Q(factorial(n-2))*((Q(-1)**n)/m**(n-1)+1/(1-m)**(n-1))-(2*w if n==2 else 0)

def multiply(a,b):
    out={}
    for i,x in a.items():
        for j,y in b.items():out[i+j]=out.get(i+j,Q(0))+x*y
    return out

def moment(a,t,n):
    # Laurent coefficients of a*cos(theta)+t*cos(2theta);constant term is the integral.
    field={-1:a/2,1:a/2,-2:t/2,2:t/2};power={0:Q(1)}
    for _ in range(n):power=multiply(power,field)
    return power.get(0,Q(0))

def energy(m,w,b,a,t):
    rho=abs(a)+abs(t);assert 0<rho<min(m,1-m)
    gradient=b*(a*a/4+t*t)
    polynomial=gradient+sum(derivative(m,w,n)*moment(a,t,n)/factorial(n) for n in range(2,5))
    fifth_bound=6/(m-rho)**4+6/(1-m-rho)**4;remainder=fifth_bound*rho**5/120
    return {'rho_bound':rho,'gradient_factor':a*a/4+t*t,'Taylor4':polynomial,'remainder5':remainder,'energy_interval':[polynomial-remainder,polynomial+remainder]}

def normal(m,w):
    b=-derivative(m,w,2)
    if b<=0:return b,None
    f3=derivative(m,w,3);f4=derivative(m,w,4);d=-f3/(12*b);terms=[f4/64,f3*d/8,3*b*d*d/4];q=sum(terms)
    return b,{'third_derivative':f3,'fourth_derivative':f4,'second_harmonic_coefficient':d,'quartic_terms':terms,'reduced_quartic':q,'complement_coercivity_normalized':3*b/8}

def finite_trial(m,w,b,d,cap):
    delta=min(m,1-m)
    for k in range(2,cap+1):
        a=delta/Q(2**k);t=d*a*a
        if abs(a)+abs(t)>=delta/2:continue
        card=energy(m,w,b,a,t);upper=card['energy_interval'][1]
        if upper<0:
            extension=-upper/(2*card['gradient_factor'])
            return {'amplitude':a,'second_harmonic_amplitude':t,'dyadic_step':k,**card,'strict_local_non_global_open_band':[b,b+extension],'energy_upper_at_band_top':upper/2}
    raise ArithmeticError('finite negative witness cap')

def classify(parent,p):
    m,w=Q(parent['mean']),Q(parent['w']);b,card=normal(m,w);trial=None
    if b<=0:status='NO_POSITIVE_MARGINAL_STIFFNESS'
    elif card['reduced_quartic']<0:
        status='MARGINAL_NOT_LOCAL_MINIMUM';trial=finite_trial(m,w,b,card['second_harmonic_coefficient'],p['amplitude_step_cap'])
    elif card['reduced_quartic']>0:status='MARGINAL_STRICT_LOCAL_MINIMUM'
    else:status='ZERO_QUARTIC_UNRESOLVED'
    return {'view_id':parent['view_id'],'w':parent['w'],'mean':parent['mean'],'parent_view':parent,'marginal_b':b,'status':status,'normal_form':card,'finite_trial':trial,'global_minimum_status':'NOT_DETERMINED'}

def sqrt_box(x,bits):
    scale=2**bits;n=isqrt((x.numerator*scale*scale)//x.denominator);lower=Q(n,scale)
    return lower,lower if lower*lower==x else Q(n+1,scale)

def locus(w,bits):
    if w<=2:return {'w':w,'status':'NO_POSITIVE_MARGINAL_DOMAIN'}
    discr=(12*w+22)**2-1008*w;lo,hi=sqrt_box(discr,bits)
    qlo=14/(12*w+22+hi);qhi=14/(12*w+22+lo)
    a,b=sqrt_box(1-4*qhi,bits);c,d=sqrt_box(1-4*qlo,bits)
    mlo,mhi=(1-d)/2,(1-a)/2
    sp0,sp1=sqrt_box(1-2/w,bits);slo,shi=(1-sp1)/2,(1-sp0)/2
    assert 0<slo<=shi<mlo<=mhi<Q(1,2)
    return {'w':w,'status':'CONTINUOUS_LOCUS_ENCLOSED','q_interval':[qlo,qhi],'lower_mean_zero_quartic_interval':[mlo,mhi],'upper_mean_zero_quartic_interval':[1-mhi,1-mlo],
        'lower_mean_positive_b_boundary_interval':[slo,shi],'negative_quartic_open_mean_bands':2,'positive_quartic_open_mean_band':1,'zero_quartic_nonlinear_classification':'UNRESOLVED'}
