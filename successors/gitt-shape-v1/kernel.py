"""Sparse exact increasing-concave Chebyshev certificates."""
from fractions import Fraction as Q

def fit(times,values):
    times=list(map(Q,times));values=list(map(Q,values))
    if len(times)!=len(values) or len(times)<2 or any(a>=b for a,b in zip(times,times[1:])):raise ValueError('two strictly ordered samples required')
    peak=max(range(len(values)),key=lambda i:values[i]);hull=[]
    def slope(a,b):return (values[b]-values[a])/(times[b]-times[a])
    for i in range(peak+1):
        while len(hull)>1 and slope(hull[-2],hull[-1])<=slope(hull[-1],i):hull.pop()
        hull.append(i)
    k=0;gap=Q(-1);critical=None
    for i,t in enumerate(times):
        if i>=peak:
            h=values[peak];w={'kind':'MONOTONE','support_index':peak,'target_index':i}
        else:
            while i>hull[k+1]:k+=1
            a,b=hull[k:k+2];weight=(times[b]-t)/(times[b]-times[a]);h=weight*values[a]+(1-weight)*values[b]
            w={'kind':'CONCAVE_CHORD','left_index':a,'right_index':b,'target_index':i,'left_weight':str(weight),'right_weight':str(1-weight)}
        if h-values[i]>gap:gap=h-values[i];critical=w
    if gap<0:raise ValueError('majorant construction')
    return {'minimum_uniform_error_V':str(gap/2),'majorant_source_knots':hull,'constant_tail_start_index':peak,'critical_dual_witness':critical,'samples_checked':len(values),'shape_class_optimum_certified':True,'positive_spectrum_existence_established':False}
