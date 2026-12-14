"""Continuous PR infinite-dilution oxygen sensitivity, exact input coefficients."""

from decimal import Context,Decimal as D,ROUND_FLOOR,ROUND_CEILING,ROUND_HALF_EVEN
from fractions import Fraction as F


class Arithmetic:
    def __init__(self,precision=80):
        self.low=Context(prec=precision,rounding=ROUND_FLOOR)
        self.high=Context(prec=precision,rounding=ROUND_CEILING)
        self.near=Context(prec=precision,rounding=ROUND_HALF_EVEN)

    def q(self,value):
        if isinstance(value,bool):raise ValueError('exact numeric coefficient required')
        value=F(value)
        return self.low.divide(D(value.numerator),D(value.denominator)),self.high.divide(D(value.numerator),D(value.denominator))
    def add(self,a,b):return self.low.add(a[0],b[0]),self.high.add(a[1],b[1])
    def sub(self,a,b):return self.low.subtract(a[0],b[1]),self.high.subtract(a[1],b[0])
    def mul(self,a,b):return min(self.low.multiply(x,y) for x in a for y in b),max(self.high.multiply(x,y) for x in a for y in b)
    def div(self,a,b):
        if b[0]<=0:raise ValueError('positive denominator required')
        return self.mul(a,(self.low.divide(D(1),b[1]),self.high.divide(D(1),b[0])))
    def unary(self,a,name):
        if a[0]<=0:raise ValueError('positive logarithm/root/exponential input required')
        method=getattr(self.near,name)
        return self.near.next_minus(method(a[0])),self.near.next_plus(method(a[1]))
    def sqrt(self,a):return self.unary(a,'sqrt')
    def log(self,a):return self.unary(a,'ln')
    def exp(self,a):
        if not -200<=a[0]<=a[1]<=200:raise ValueError('bounded exponential domain required')
        return self.near.next_minus(self.near.exp(a[0])),self.near.next_plus(self.near.exp(a[1]))
    def box(self,lo,hi):
        lo,hi=F(lo),F(hi)
        if lo>hi:raise ValueError('ordered exact input box required')
        return self.q(lo)[0],self.q(hi)[1]


def dump(box):return [str(x) for x in box]


class Kernel:
    def __init__(self,card):
        self.o=Arithmetic();self.R=F(card['R_J_mol_K']);self.species={}
        if self.R<=0:raise ValueError('positive gas constant required')
        for name in ('H2O_g','O2_g'):
            record=card['species'][name];tc,pc,w=(F(record[k]) for k in ('Tc_K','pc_Pa','acentric'))
            if min(tc,pc)<=0 or not -1<w<1:raise ValueError('critical parameter domain')
            k=F('.37464')+F('1.54226')*w-F('.26992')*w*w
            self.species[name]={'tc':tc,'k':k,'ac':F('.45724')*self.R**2*tc**2/pc,'b':F('.07780')*self.R*tc/pc}
        self.cache={}

    def properties(self,T,name):
        o=self.o;p=self.species[name]
        alpha=o.add(o.q(1),o.mul(o.q(p['k']),o.sub(o.q(1),o.sqrt(o.div(T,o.q(p['tc']))))))
        if alpha[0]<=0:raise ValueError('positive PR alpha factor required')
        return o.mul(o.q(p['ac']),o.mul(alpha,alpha))

    def scales(self,T):
        o=self.o;b=self.species['H2O_g']['b'];a=self.properties(T,'H2O_g')
        Q=o.div(o.mul(o.q(self.R),T),o.q(b))
        A=o.div(a,o.mul(o.q(b*self.R),T))
        return Q,A

    def pressure(self,T,w):
        o=self.o;Q,A=self.scales(T)
        denominator=o.sub(o.add(o.mul(w,w),o.mul(o.q(2),w)),o.q(1))
        return o.mul(Q,o.sub(o.div(o.q(1),o.sub(w,o.q(1))),o.div(A,denominator)))

    def corner_bracket(self,T,P,upper):
        o=self.o;lo=F(1)+F(1,2**20);hi=F(upper)
        for _ in range(64):
            middle=(lo+hi)/2;value=self.pressure(o.q(T),o.q(middle))
            if value[0]>P:lo=middle
            elif value[1]<P:hi=middle
            else:break
        return lo,hi

    def water(self,Tlo,Thi,Plo,Phi):
        key=tuple(map(F,(Tlo,Thi,Plo,Phi)))
        if key in self.cache:return self.cache[key]
        Tlo,Thi,Plo,Phi=key;o=self.o;T=o.box(Tlo,Thi);p=self.species['H2O_g']
        if not 500<=Tlo<=Thi<=600 or not 10000<=Plo<=Phi<=12500000:raise ValueError('unchanged Henry T/P domain required')
        if not Thi<p['tc'] or p['k']<=0:raise ValueError('subcritical decreasing water attraction required')
        Q,A=self.scales(T)
        low=F(1)+F(1,2**20)
        if self.pressure(o.q(Tlo),o.q(low))[0]<=Phi:raise ValueError('initial dense bracket not proved')
        high=None
        for n in range(33,129):
            w=F(n,32)
            if self.pressure(o.q(Thi),o.q(w))[1]<Plo:high=w;break
        if high is None:raise ValueError('dense upper bracket absent in fixed search domain')
        margin=None
        # Closed polynomial extends to w=1; p itself is singular there.
        for j in range(64):
            w=o.box(1+(high-1)*j/64,1+(high-1)*(j+1)/64)
            den=o.sub(o.add(o.mul(w,w),o.mul(o.q(2),w)),o.q(1))
            d=o.sub(w,o.q(1))
            value=o.sub(o.mul(den,den),o.mul(A,o.mul(o.add(o.mul(o.q(2),w),o.q(2)),o.mul(d,d))))
            if value[0]<=0:raise ValueError('dense mechanical monotonicity unresolved')
            margin=value[0] if margin is None else min(margin,value[0])
        lower=self.corner_bracket(Tlo,Phi,high)[0]
        upper=self.corner_bracket(Thi,Plo,high)[1]
        left=o.sub(self.pressure(o.q(Tlo),o.q(lower)),o.q(Phi))[0]
        right=o.sub(o.q(Plo),self.pressure(o.q(Thi),o.q(upper)))[0]
        if left<=0 or right<=0:raise ValueError('strict universal root bracket failed')
        result={'w_bracket_exact':[str(lower),str(upper)],'monotonic_w_support_exact':['1',str(high)],
                'derivative_polynomial_lower':str(margin),'lower_pressure_margin_Pa':str(left),'upper_pressure_margin_Pa':str(right)}
        self.cache[key]=result
        return result

    def log_henry(self,T,P,w,k):
        o=self.o;k=F(k)
        if not -F('.05')<=k<=F('.05'):raise ValueError('registered authored interaction domain')
        aw=self.properties(T,'H2O_g');ao=self.properties(T,'O2_g');Q,A=self.scales(T)
        beta=self.species['O2_g']['b']/self.species['H2O_g']['b'];sq=o.sqrt(o.q(2))
        first=o.log(o.div(Q,o.sub(w,o.q(1))))
        second=o.mul(o.q(beta),o.sub(o.div(o.mul(P,w),Q),o.q(1)))
        cross=o.sub(o.mul(o.q(2*(1-k)),o.sqrt(o.div(ao,aw))),o.q(beta))
        ratio=o.div(o.add(o.add(w,o.q(1)),sq),o.sub(o.add(w,o.q(1)),sq))
        third=o.mul(o.div(A,o.mul(o.q(2),sq)),o.mul(cross,o.log(ratio)))
        return o.sub(o.add(first,second),third)

    def cell(self,Tlo,Thi,Plo,Phi,k):
        certificate=self.water(Tlo,Thi,Plo,Phi);o=self.o
        w=o.box(*certificate['w_bracket_exact']);log=self.log_henry(o.box(Tlo,Thi),o.box(Plo,Phi),w,k)
        return {'T_K_exact':[str(F(Tlo)),str(F(Thi))],'P_Pa_exact':[str(F(Plo)),str(F(Phi))],
                **certificate,'ln_k_over_1Pa':dump(log),'k_Pa':dump(o.exp(log))}
