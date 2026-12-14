"""Separate Decimal100 functions and rational branch-certificate reconstruction."""

from decimal import Context,Decimal as D,ROUND_FLOOR,ROUND_CEILING,ROUND_HALF_EVEN
from fractions import Fraction as F


LO=Context(prec=100,rounding=ROUND_FLOOR);HI=Context(prec=100,rounding=ROUND_CEILING)
NEAR=Context(prec=100,rounding=ROUND_HALF_EVEN)


def q(x):
    x=F(x);return LO.divide(D(x.numerator),D(x.denominator)),HI.divide(D(x.numerator),D(x.denominator))
def box(a,b):return q(a)[0],q(b)[1]
def add(a,b):return LO.add(a[0],b[0]),HI.add(a[1],b[1])
def sub(a,b):return LO.subtract(a[0],b[1]),HI.subtract(a[1],b[0])
def mul(a,b):return min(LO.multiply(x,y) for x in a for y in b),max(HI.multiply(x,y) for x in a for y in b)
def div(a,b):
    if b[0]<=0:raise ValueError('reference positive denominator')
    return mul(a,(LO.divide(D(1),b[1]),HI.divide(D(1),b[0])))
def unary(a,name):
    method=getattr(NEAR,name)
    return NEAR.next_minus(method(a[0])),NEAR.next_plus(method(a[1]))


class Reference:
    def __init__(self,card):
        self.R=F(card['R_J_mol_K']);self.p={}
        for name in ('H2O_g','O2_g'):
            v=card['species'][name];T,P,w=(F(v[k]) for k in ('Tc_K','pc_Pa','acentric'))
            self.p[name]=(T,F('.37464')+F('1.54226')*w-F('.26992')*w*w,
                          F('.45724')*self.R**2*T**2/P,F('.07780')*self.R*T/P)

    def attraction(self,T,name):
        tc,k,ac,_=self.p[name]
        z=add(q(1),mul(q(k),sub(q(1),unary(div(T,q(tc)),'sqrt'))))
        if z[0]<=0:raise ValueError('reference alpha domain')
        return mul(q(ac),mul(z,z))

    def pressure(self,T,w):
        b=self.p['H2O_g'][3];attraction=self.attraction(T,'H2O_g')
        v=mul(q(b),w)
        denominator=sub(add(mul(v,v),mul(q(2*b),v)),q(b*b))
        return sub(div(mul(q(self.R),T),sub(v,q(b))),div(attraction,denominator))

    def audit(self,cell,k):
        Tlo,Thi=map(F,cell['T_K_exact']);Plo,Phi=map(F,cell['P_Pa_exact']);wl,wh=map(F,cell['w_bracket_exact'])
        _,high=map(F,cell['monotonic_w_support_exact'])
        if not 1<wl<=wh<high:raise ValueError('reference dense root support')
        checks=1
        b=self.p['H2O_g'][3];T=box(Tlo,Thi);water=self.attraction(T,'H2O_g')
        a=div(water,mul(q(b*self.R),T))
        minimum=None
        for j in range(64):
            lo=1+(high-1)*j/64;hi=1+(high-1)*(j+1)/64
            # Exact Fraction lower bound, independent of primary polynomial ops.
            value=(lo*lo+2*lo-1)**2-F(a[1])*(2*hi+2)*(hi-1)**2
            if value<=0:raise ValueError('reference dense monotonicity failed')
            checks+=1
            minimum=value if minimum is None else min(minimum,value)
        if F(cell['derivative_polynomial_lower'])>minimum:raise ValueError('overstated derivative lower certificate')
        checks+=1
        left=F(self.pressure(q(Tlo),q(wl))[0])-Phi
        right=Plo-F(self.pressure(q(Thi),q(wh))[1])
        if min(left,right)<=0 or F(cell['lower_pressure_margin_Pa'])>left or F(cell['upper_pressure_margin_Pa'])>right:
            raise ValueError('reference root-bracket margin failed')
        checks+=1
        oxygen=self.attraction(T,'O2_g');w=box(wl,wh);P=box(Plo,Phi)
        rt=mul(q(self.R),T);volume=mul(q(b),w);beta=self.p['O2_g'][3]/b;sq=unary(q(2),'sqrt')
        # Molar-volume form: a separately written version of the same log identity.
        first=unary(div(rt,sub(volume,q(b))),'ln')
        second=mul(q(beta),sub(div(mul(P,volume),rt),q(1)))
        coefficient=div(water,mul(q(2*b),mul(sq,rt)))
        cross=sub(mul(q(2*(1-F(k))),unary(div(oxygen,water),'sqrt')),q(beta))
        numerator=add(volume,mul(add(q(1),sq),q(b)))
        denominator=add(volume,mul(sub(q(1),sq),q(b)))
        logarithm=sub(add(first,second),mul(coefficient,mul(cross,unary(div(numerator,denominator),'ln'))))
        volume_logarithm=logarithm
        # Primary uses a scaled-volume form with fewer dependencies. Compare
        # actual point witnesses separately; here reconstruct its interval form.
        Q=div(rt,q(b));A=div(water,mul(q(b),rt))
        first=unary(div(Q,sub(w,q(1))),'ln')
        second=mul(q(beta),sub(div(mul(P,w),Q),q(1)))
        ratio=div(add(add(w,q(1)),sq),sub(add(w,q(1)),sq))
        logarithm=sub(add(first,second),mul(div(A,mul(q(2),sq)),mul(cross,unary(ratio,'ln'))))
        lo,hi=map(D,cell['ln_k_over_1Pa'])
        if max(lo,volume_logarithm[0])>min(hi,volume_logarithm[1]):raise ValueError('independent molar-volume formula disjoint')
        checks+=1
        for field,value in (('ln_k_over_1Pa',logarithm),('k_Pa',unary(logarithm,'exp'))):
            lo,hi=map(D,cell[field])
            if not lo<=value[0]<=value[1]<=hi:raise ValueError('reference arithmetic enclosure not contained:'+field)
            checks+=1
        return checks
