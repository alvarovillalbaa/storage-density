"""Independent physical-volume roots and extensive-Helmholtz phase potentials."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path
R=D('8.31446261815324')
def context():return Context(prec=110,rounding=ROUND_HALF_EVEN)
p=Path(__file__).resolve().parent.parent/'reactive-mixture-v1/helmholtz.py'
spec=importlib.util.spec_from_file_location('phase_frozen_extensive_helmholtz',p);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def dec(q):return D(q.numerator)/D(q.denominator)
def volume_roots(T,P,n,card,kij):
    N,a,b=h.mixing(T,n,card,kij)
    c2=P*b-R*T;c1=-3*P*b*b-2*R*T*b+a;c0=P*b*b*b+R*T*b*b-a*b
    def f(v):return ((P*v+c2)*v+c1)*v+c0
    def df(v):return (3*P*v+2*c2)*v+c1
    hi=max(D(1),4*R*T/P,4*b);cuts=[b,hi];disc=c2*c2-3*P*c1
    if disc>0:
        cuts.extend(v for v in ((-c2-disc.sqrt())/(3*P),(-c2+disc.sqrt())/(3*P)) if b<v<hi)
    elif abs(disc)<D('1e-80'):raise ArithmeticError('ambiguous volume-polynomial derivative roots')
    cuts.sort();answer=[]
    for left,right in zip(cuts,cuts[1:]):
        fl,fr=f(left),f(right)
        if fl==0 or fr==0:raise ArithmeticError('unresolved repeated physical-volume root')
        if fl*fr>=0:continue
        v=(left+right)/2
        for _ in range(360):
            fv=f(v);der=df(v);scale=max(abs(P*v**3),abs(c2*v*v),abs(c1*v),abs(c0),D('1e-100'))
            if abs(fv)<D('1e-85')*scale:break
            if fl*fv>0:left,fl=v,fv
            else:right=v
            candidate=v-fv/der if der else (left+right)/2
            v=candidate if left<candidate<right else (left+right)/2
        else:raise ArithmeticError('all-root physical-volume Newton exhausted')
        if v<=b:raise ArithmeticError('nonphysical volume root')
        answer.append(v)
    if not answer:raise ArithmeticError('no independent physical volume root')
    return sorted(answer),a,b

def state(T,P,composition,card,kij):
    with localcontext(context()):
        T,P=D(T),D(P);q=list(map(F,composition));x=[dec(v) for v in q];N=sum(x);volumes,a,b=volume_roots(T,P,x,card,kij);mix=sum((v*v.ln() for v in x if v),D(0));records=[]
        for v in volumes:
            V=N*v;Z=P*v/(R*T);ar=h.ares(h.variable(T,4),h.variable(V,3),[h.variable(v,i) for i,v in enumerate(x)],card,kij);g=(ar.v+P*V-N*R*T-N*R*T*Z.ln())/(N*R*T);phi=[ar.d[i]/(R*T)-Z.ln() for i in range(3)];pv=-R*T/(v-b)**2+a*(2*v+2*b)/(v*v+2*b*v-b*b)**2
            records.append({'Z':Z,'v_m3_mol':v,'g_res_over_RT':g,'mixing_G_over_RT':mix+g,'ln_phi':phi,'mechanically_stable':pv<0,'pressure_from_A_Pa':N*R*T/V-ar.d[3]})
        selected=min((i for i,r in enumerate(records) if r['mechanically_stable']),key=lambda i:records[i]['mixing_G_over_RT'])
        return {'composition_exact':composition,'roots':records,'selected_index':selected}

def tpd(parent,trial,index):
    with localcontext(context()):
        z=[dec(F(v)) for v in parent['composition_exact']];y=[dec(F(v)) for v in trial['composition_exact']];mu=[v.ln()+phi for v,phi in zip(z,parent['roots'][parent['selected_index']]['ln_phi'])]
        return trial['roots'][index]['mixing_G_over_RT']-sum((a*b for a,b in zip(y,mu)),D(0))
def delta(parent,daughter,index,remainder,beta):
    with localcontext(context()):
        b=dec(F(beta));return b*daughter['roots'][index]['mixing_G_over_RT']+(1-b)*remainder['roots'][remainder['selected_index']]['mixing_G_over_RT']-parent['roots'][parent['selected_index']]['mixing_G_over_RT']
