"""Exact closed-domain spectra,global sufficient bound and trial energies."""
from fractions import Fraction as Q
from math import comb,isqrt


def sign(x):return 'POSITIVE' if x>0 else 'NEGATIVE' if x<0 else 'ZERO'


def root_bounds(x):
    if x<0:raise ValueError('nonnegative radicand')
    scale=2**80;n=isqrt(x.numerator*scale*scale//x.denominator);lo=Q(n,scale)
    return [lo,lo if lo*lo==x else Q(n+1,scale)]


def profile(w,b):
    w,b=Q(w),Q(b)
    if w<0 or b<=0:raise ValueError('nonnegative interaction,positive gradient')
    v=2*w-b;margin=4-v
    if v>4:
        width=root_bounds(1-4/v);lower=[(1-width[1])/2,(1-width[0])/2];upper=[1-lower[1],1-lower[0]]
        spin={'status':'OPEN_GROWING_INTERVAL','width':width,'lower_boundary':lower,'upper_boundary':upper,'endpoints_are_marginal':True}
    else:spin={'status':'CENTER_MARGINAL_ONLY' if v==4 else 'STRICT_DECAY_ALL_MEANS','width':[Q(0)]*2,'lower_boundary':None,'upper_boundary':None,'endpoints_are_marginal':v==4}
    return {'w':w,'b':b,'global_certificate_margin':margin,'uniform_unique_global_minimum_certified':margin>=0,'finite_spinodal':spin}


def state(w,x,b,cap=64):
    w,x,b=Q(w),Q(x),Q(b)
    if not 0<x<1 or w<0 or b<=0 or cap<1:raise ValueError('state domain')
    h=1/(x*(1-x))-2*w;modes=[]
    for n in range(1,cap+1):
        H=h+b*n*n;sigma=-n*n*H;modes.append({'n':n,'hessian':H,'sigma':sigma,'status':'GROWING' if sigma>0 else 'DECAYING' if sigma<0 else 'NEUTRAL'})
        if H>0:break
    else:raise ValueError('mode budget before strict tail')
    N=modes[-1]['n'];difference=-(2*N+1)*(h+b*(2*N*N+2*N+1));assert difference<0
    best=max(r['sigma'] for r in modes);first=h+b
    return {'w':w,'x':x,'b':b,'bulk_curvature':h,'bulk_curvature_sign':sign(h),'first_hessian':first,
        'linear_status':'GROWING' if first<0 else 'DECAYING' if first>0 else 'MARGINAL',
        'global_status':'UNIFORM_UNIQUE_GLOBAL_MINIMUM' if b+4-2*w>=0 else 'NOT_DETERMINED',
        'constant_mode_excluded_by_fixed_mean':True,'modes':modes,'growing_modes':[r['n'] for r in modes if r['sigma']>0],
        'neutral_modes':[r['n'] for r in modes if r['sigma']==0],'largest_growth':best,'largest_growth_modes':[r['n'] for r in modes if r['sigma']==best],
        'tail':{'first_omitted_n':N+1,'last_retained_hessian':h+b*N*N,'next_minus_last_sigma':difference,'all_omitted_strictly_decaying':True,'all_omitted_below_last_retained_sigma':True}}


def trial(w,b,a,terms=16):
    w,b,a=Q(w),Q(b),Q(a)
    if w<0 or b<=0 or not 0<a<=Q(1,4) or terms<1:raise ValueError('trial domain')
    entropy=sum(Q(comb(2*k,k),2*k*(2*k-1))*a**(2*k) for k in range(1,terms+1))
    ratio=4*a*a;tail=ratio**(terms+1)/((2*terms+2)*(2*terms+1)*(1-ratio))
    lo=(b/4-w/2)*a*a+entropy;hi=lo+tail
    return {'w':w,'b':b,'mean':Q(1,2),'a':a,'composition_range':[Q(1,2)-a,Q(1,2)+a],
        'mean_residual':Q(0),'natural_and_no_flux_boundaries_exact':True,'quadratic_coefficient':(4-2*w+b)/4,
        'gradient_energy':b*a*a/4,'enthalpy_change':-w*a*a/2,'entropy_partial_sum':entropy,'entropy_terms':terms,'tail_upper':tail,
        'energy_change_interval':[lo,hi],'status':'LOWER_ENERGY_TRIAL' if hi<0 else 'RAISED_ENERGY_TRIAL' if lo>0 else 'UNRESOLVED',
        'stationary_or_global_optimizer_claimed':False}
