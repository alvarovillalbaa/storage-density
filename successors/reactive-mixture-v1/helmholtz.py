"""Independent extensive Helmholtz differentiation and Gibbs minimization."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
R=D('8.31446261815324')
SPECIES=('H2_g','O2_g','H2O_g')
def context():return Context(prec=110,rounding=ROUND_HALF_EVEN)

class Jet:
    def __init__(self,v,grad=None):self.v=D(v);self.d=tuple(D(x) for x in (grad or [0]*5))
    def __add__(self,b):
        b=jet(b);return Jet(self.v+b.v,[x+y for x,y in zip(self.d,b.d)])
    __radd__=__add__
    def __neg__(self):return Jet(-self.v,[-v for v in self.d])
    def __sub__(self,b):return self+-jet(b)
    def __rsub__(self,b):return jet(b)+-self
    def __mul__(self,b):
        b=jet(b);return Jet(self.v*b.v,[x*b.v+y*self.v for x,y in zip(self.d,b.d)])
    __rmul__=__mul__
    def __truediv__(self,b):
        b=jet(b);return Jet(self.v/b.v,[(x*b.v-y*self.v)/(b.v*b.v) for x,y in zip(self.d,b.d)])
    def __rtruediv__(self,b):return jet(b)/self
    def sqrt(self):
        v=self.v.sqrt();return Jet(v,[x/(2*v) for x in self.d])
    def ln(self):return Jet(self.v.ln(),[x/self.v for x in self.d])
def jet(x):return x if isinstance(x,Jet) else Jet(x)
def variable(x,index):
    d=[0]*5;d[index]=1;return Jet(x,d)

def parameters(T,card):
    a=[];b=[]
    for species in SPECIES:
        s=card['species'][species];tc,pc,w=(D(s[k]) for k in ('Tc_K','pc_Pa','acentric'));k=D('.37464')+D('1.54226')*w-D('.26992')*w*w;alpha=1+k*(1-(T/tc).sqrt())
        a.append(D('.45724')*R*R*tc*tc/pc*alpha*alpha);b.append(D('.07780')*R*tc/pc)
    return a,b
def mixing(T,n,card,kij):
    a,b=parameters(T,card);N=sum(n);bn=sum((ni*bi for ni,bi in zip(n,b)),D(0));an=sum((n[i]*n[j]*(1-D(kij[i][j]))*(a[i]*a[j]).sqrt() for i in range(3) for j in range(3)),D(0));return N,an/(N*N),bn/N

def volume(T,P,n,card,kij):
    """Safeguarded vapor-volume Newton followed by quadratic deflation."""
    N,a,b=mixing(T,n,card,kij);v=R*T/P
    # Registered dilute branch Z>0.5 is bounded away from the small-volume roots.
    lo=max(b*(1+D('1e-40')),R*T/(2*P));hi=2*R*T/P
    def f(v):return R*T/(v-b)-a/(v*v+2*b*v-b*b)-P
    if f(lo)<=0 or f(hi)>=0:raise ValueError('vapor volume bracket not admitted')
    for _ in range(180):
        value=f(v);der=-R*T/(v-b)**2+a*(2*v+2*b)/(v*v+2*b*v-b*b)**2
        if value>0:lo=v
        else:hi=v
        if abs(value)<D('1e-80')*P:break
        candidate=v-value/der
        v=candidate if lo<candidate<hi else (lo+hi)/2
    else:raise ArithmeticError('independent vapor-volume solve exhausted')
    Z=P*v/(R*T);A=a*P/(R*T)**2;B=b*P/(R*T);c2=B-1;c1=A-2*B-3*B*B;q1=c2+Z;q0=c1+Z*q1;disc=q1*q1-4*q0;roots=[Z]
    if disc>0:roots.extend(x for x in ((-q1-disc.sqrt())/2,(-q1+disc.sqrt())/2) if x>B)
    elif abs(disc)<D('1e-70'):raise ArithmeticError('ambiguous repeated deflated root')
    return v,sorted(roots),a,b

def ares(T,V,n,card,kij):
    """Extensive residual A at fixed T,V,n;works for Decimal or five-variable jets."""
    a,b=parameters(T,card);N=sum(n);bn=sum((ni*bi for ni,bi in zip(n,b)),0);an=sum((n[i]*n[j]*(1-D(kij[i][j]))*(a[i]*a[j]).sqrt() for i in range(3) for j in range(3)),0);sq=D(2).sqrt()
    return -N*R*T*(1-bn/V).ln()-an/(2*sq*bn)*((V+(1+sq)*bn)/(V+(1-sq)*bn)).ln()

def state(T,P,n,card,kij,derivatives=True):
    T,P=D(T),D(P);n=[D(x) for x in n];N=sum(n);v,roots,a,b=volume(T,P,n,card,kij);V=N*v;Z=P*v/(R*T);A=ares(T,V,n,card,kij);g=A+P*V-N*R*T-N*R*T*Z.ln()
    out={'Z':Z,'v_m3_mol':v,'g_res_J_mol':g/N,'roots_Z':roots}
    if derivatives:
        j=ares(variable(T,4),variable(V,3),[variable(x,i) for i,x in enumerate(n)],card,kij)
        phi=[j.d[i]/(R*T)-Z.ln() for i in range(3)];s=-j.d[4]+N*R*Z.ln();h=g+T*s
        out.update(ln_phi=phi,h_res_J_mol=h/N,s_res_J_mol_K=s/N,pressure_from_A_Pa=N*R*T/V-j.d[3])
    # Gibbs comparison at fixed composition only,not tangent-plane stability.
    sq=D(2).sqrt();phase=[]
    for zz in roots:
        vv=zz*R*T/P;pv=-R*T/(vv-b)**2+a*(2*vv+2*b)/(vv*vv+2*b*vv-b*b)**2
        ar=ares(T,N*vv,n,card,kij);gg=(ar+P*N*vv-N*R*T-N*R*T*zz.ln())/(N*R*T);phase.append({'Z':zz,'g_res_over_RT':gg,'mechanically_stable':pv<0})
    if Z<=D('.5') or not phase[-1]['mechanically_stable'] or phase[-1]['g_res_over_RT']-min(x['g_res_over_RT'] for x in phase if x['mechanically_stable'])>D('1e-50'):raise ValueError('independent fixed-composition phase admission failed')
    out['phase_records']=phase;return out

def reference(T,card):
    h=[];s=[]
    for name in SPECIES:
        branches=card['species'][name]['branches'];branch=branches[1] if name=='O2_g' and T>=700 else branches[0]
        if not D(branch['temperature_min_K'])<=T<=D(branch['temperature_max_K']):raise ValueError('independent Shomate extrapolation')
        A,B,C,E4,E,F0,G,H=(D(branch['coefficients'][k]) for k in 'ABCDEFGH');t=T/1000
        enthalpy=1000*(A*t+B*t*t/2+C*t*t*t/3+E4*t*t*t*t/4-E/t+F0)
        entropy=A*t.ln()+B*t+C*t*t/2+E4*t*t*t/3-E/(2*t*t)+G;h.append(enthalpy);s.append(entropy)
    return {'h0':h,'s0':s,'mu0':[a-T*b for a,b in zip(h,s)]}

def total(T,P,u,card,kij,standard):
    delta=(-u).exp();n=[2*delta,delta,2*(1-delta)];N=2+delta;out=state(T,P,n,card,kij,derivatives=False)
    ideal=sum((ni*(mu+R*T*(ni/N*P/100000).ln()) for ni,mu in zip(n,standard['mu0'])),D(0))
    return ideal+N*out['g_res_J_mol']

def equilibrium(T,P,card,kij,standard):
    """Minimize total G in log-depletion;does not use primary fugacity/affinity."""
    with localcontext(context()):
        T,P=D(T),D(P);lo,hi=D('1e-8'),D(180);ratio=(D(5).sqrt()-1)/2;c=hi-ratio*(hi-lo);d=lo+ratio*(hi-lo);fc=total(T,P,c,card,kij,standard);fd=total(T,P,d,card,kij,standard)
        for iterations in range(240):
            if fc<fd:hi,d,fd=d,c,fc;c=hi-ratio*(hi-lo);fc=total(T,P,c,card,kij,standard)
            else:lo,c,fc=c,d,fd;d=lo+ratio*(hi-lo);fd=total(T,P,d,card,kij,standard)
            if hi-lo<D('1e-29'):break
        else:raise ArithmeticError('independent Gibbs minimization exhausted')
        u=(lo+hi)/2;delta=(-u).exp();n=[2*delta,delta,2*(1-delta)];point=state(T,P,n,card,kij)
        mu=[m+R*T*(ni/sum(n)*P/100000).ln()+R*T*phi for m,ni,phi in zip(standard['mu0'],n,point['ln_phi'])]
        return {'log_unreacted_inverse':u,'unreacted_fraction':delta,'extent':1-delta,'log_interval':[lo,hi],'iterations':iterations+1,'G_total_J':total(T,P,u,card,kij,standard),'affinity_derivative_J_per_extent':-2*mu[0]-mu[1]+2*mu[2],'point':point}

def ideal_equilibrium(T,P,standard):
    with localcontext(context()):
        k=(-(2*standard['mu0'][2]-2*standard['mu0'][0]-standard['mu0'][1])/(R*T)).exp();coefficient=k*P/100000-1;lo,hi=D(0),D(1)
        for _ in range(360):
            mid=(lo+hi)/2;value=coefficient*mid**3+3*mid-2
            if value<0:lo=mid
            else:hi=mid
            if hi-lo<D('1e-35')*max(D('1e-80'),mid):break
        else:raise ArithmeticError('ideal depletion cubic budget exhausted')
        return (lo+hi)/2
