"""Exact convex/decreasing uniform approximation and finite-window slow modes."""
from fractions import Fraction as Q
import record


def fit(times,values):
    if len(times)!=len(values) or len(times)<2 or not all(a<b for a,b in zip(times,times[1:])):raise ValueError('two or more strictly ordered points')
    minimum=min(range(len(values)),key=lambda i:values[i]);hull=[]
    def slope(a,b):return (values[b]-values[a])/(times[b]-times[a])
    for i in range(minimum+1):
        while len(hull)>1 and slope(hull[-2],hull[-1])>=slope(hull[-1],i):hull.pop()
        hull.append(i)
    curve=[];witnesses=[];k=0
    for i,t in enumerate(times):
        if i>=hull[-1]:
            v=values[hull[-1]];w={'kind':'MONOTONE','source_index':hull[-1],'target_index':i}
        else:
            while i>hull[k+1]:k+=1
            a,b=hull[k:k+2];alpha=(times[b]-t)/(times[b]-times[a]);beta=1-alpha;v=alpha*values[a]+beta*values[b]
            w={'kind':'CONVEX_CHORD','left_index':a,'right_index':b,'target_index':i,'left_weight':alpha,'right_weight':beta}
        assert v<=values[i];curve.append(v);witnesses.append(w)
    gaps=[a-b for a,b in zip(values,curve,strict=True)];j=max(range(len(gaps)),key=lambda i:gaps[i]);eta=gaps[j]/2
    fitted=[v+eta for v in curve];assert max(abs(a-b) for a,b in zip(fitted,values,strict=True))==eta
    return {'minimum_uniform_error_V':eta,'minorant_source_knots':hull,'critical_dual_witness':witnesses[j],
        'fitted_oriented_curve_sha256':record.digest(list(zip(times,fitted))),'samples_checked':len(values),
        'shape_class_optimum_certified':True,'passive_RC_existence_established':False}


def slow_mode(c,epsilon,T):
    c,epsilon,T=map(Q,[c,epsilon,T])
    if min(c,epsilon,T)<=0 or epsilon>c:raise ValueError('positive controls with epsilon<=amplitude')
    tau=c*T/epsilon;x=T/tau;term=Q(1);lower=term
    for k in range(1,51):term*=x/k;lower+=term
    upper=lower+term*x/51/(1-x/52);decay_lo,decay_hi=1/upper,1/lower
    error=[c*(1-decay_hi),c*(1-decay_lo)];assert 0<error[0]<=error[1]<=epsilon
    return {'amplitude_V':c,'allowance_V':epsilon,'horizon_h':T,'tau_h':tau,'initial_curve_difference_V':Q(0),'asymptote_shift_oriented_V':-c,
        'supremum_curve_difference_V':error,'within_allowance':True,'conditional_on_initial_passive_curve':True,'source_trace_fit_claimed':False}
