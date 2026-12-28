"""Sixth-order reduction and fixed finite three-mode energy enclosures."""
from fractions import Fraction as Q
from math import factorial
import sixth_interval as I

def moments(a,t,v,order):
    field={-1:I.scale(Q(1,2),a),1:I.scale(Q(1,2),a),-2:I.scale(Q(1,2),t),2:I.scale(Q(1,2),t),-3:I.scale(Q(1,2),v),3:I.scale(Q(1,2),v)}
    out=[];power={0:I.point(1)}
    for _ in range(order):
        result={}
        for i,x in power.items():
            for j,y in field.items():result[i+j]=I.add(result.get(i+j,I.point(0)),I.mul(x,y))
        power=result;out.append(power.get(0,I.point(0)))
    return out

def derivative(m,w,n):
    first=I.div(I.point((-1)**n),I.power(m,n-1));second=I.div(I.point(1),I.power(I.sub(I.point(1),m),n-1))
    value=I.scale(factorial(n-2),I.add(first,second))
    return I.rounded(I.sub(value,I.point(2*w)) if n==2 else value)

def coefficients(q,m,w):
    b=I.rounded(I.sub(I.point(2*w),I.div(I.point(1),q)));f3=derivative(m,w,3);f4=derivative(m,w,4);f5=derivative(m,w,5);f6=derivative(m,w,6)
    d=I.rounded(I.neg(I.div(f3,I.scale(12,b))));g=I.rounded(I.add(I.scale(Q(1,4),I.mul(f3,d)),I.scale(Q(1,48),f4)));e=I.rounded(I.neg(I.div(g,I.scale(4,b))))
    quartic=I.sub(I.scale(Q(1,64),f4),I.div(I.power(f3,2),I.scale(192,b)))
    terms=[I.scale(2,I.mul(b,I.power(e,2))),I.mul(g,e),I.scale(Q(1,16),I.mul(f4,I.power(d,2))),I.scale(Q(1,96),I.mul(f5,d)),I.scale(Q(1,2304),f6)]
    sixth=I.total(terms);assert b[0]>0 and quartic[0]<=0<=quartic[1] and sixth[0]>0
    return {'b_interval':b,'d_interval':d,'e_interval':e,'third_mode_linear_coefficient':g,'quartic_interval':quartic,'sixth_terms':terms,'sixth_interval':sixth,'complement_coercivity_normalized':I.scale(Q(3,8),b)}

def energy(m,w,b,a,t,v):
    rho=max(map(abs,a))+max(map(abs,t))+max(map(abs,v));assert 0<rho<min(m[0],1-m[1])
    gradient=I.mul(b,I.total([I.scale(Q(1,4),I.power(a,2)),I.power(t,2),I.scale(Q(9,4),I.power(v,2))]));ms=moments(a,t,v,8)
    polynomial=I.add(gradient,I.total(I.scale(Q(1,factorial(n)),I.mul(derivative(m,w,n),ms[n-1])) for n in range(2,9)))
    remainder=(1/(m[0]-rho)**8+1/(1-m[1]-rho)**8)*rho**9/72
    return {'rho_bound':rho,'Taylor8_interval':polynomial,'remainder9':remainder,'energy_interval':[polynomial[0]-remainder,polynomial[1]+remainder]}

def boundary(locus,side,p):
    q=tuple(map(Q,locus['q_interval']));m=tuple(map(Q,locus['lower_mean_zero_quartic_interval' if side=='lower' else 'upper_mean_zero_quartic_interval']));w=Q(locus['w']);card=coefficients(q,m,w)
    delta=min(m[0],1-m[1]);scaled=delta*2**p['amplitude_base_bits'];base=Q(scaled.numerator//scaled.denominator,2**p['amplitude_base_bits']);assert 0<base<=delta
    trials=[]
    for k in p['amplitude_steps']:
        a=base/2**k;t=I.scale(a*a,card['d_interval']);v=I.scale(a**3,card['e_interval']);check=energy(m,w,card['b_interval'],I.point(a),t,v)
        lo,hi=check['energy_interval'];status='POSITIVE_ENERGY' if lo>0 else 'NEGATIVE_ENERGY' if hi<0 else 'ENERGY_SIGN_UNRESOLVED'
        trials.append({'amplitude_step':k,'amplitude':a,'second_amplitude_interval':t,'third_amplitude_interval':v,**check,'scaled_energy_interval':[lo/a**6,hi/a**6],'status':status})
    return {'boundary_id':'w'+str(w)+':'+side,'w':str(w),'side':side,'parent_locus':locus,'q_interval':q,'mean_interval':m,'coefficients':card,'amplitude_base':base,
        'classification':'ZERO_QUARTIC_STRICT_LOCAL_MINIMUM','global_minimum_status':'NOT_ASSESSED_BY_LOCAL_REDUCTION','trials':trials}

def proof_card():
    return {'q_domain':['0','1/4'],'q_domain_open':True,'numerator_power_coefficients':['1','-9','29','-31'],
        'Bernstein_coefficients_on_t_equals_4q':['1','1/4','5/48','5/64'],'denominator':'192*q^5*(1-4*q)',
        'sixth_order_identity':'Q6=(1-9*q+29*q^2-31*q^3)/(192*q^5*(1-4*q))','full_complement_controlled':True,
        'all_positive_b_zero_quartic_points':'STRICT_LOCAL_UNIFORM_MINIMUM','w_equals_2_endpoint_included':False,'global_phase_map_solved':False}
