"""All-volume binary PR supporting-plane interval bounds and domain partition."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from interval import I,J,LOW,HIGH,NEAR,entropy


def coefficients(T,P,card,k):
    T,P=I(T),I(P);R=I(card['R_J_mol_K'])
    def pure(s):
        c=card['species'][s];tc,pc,w=(I(c[key]) for key in ['Tc_K','pc_Pa','acentric']);alpha=I('.37464')+I('1.54226')*w-I('.26992')*w**2
        a=I('.45724')*(R*tc)**2/pc*(1+alpha*(1-(T/tc).sqrt()))**2;b=I('.07780')*R*tc/pc;return a,b
    ao,bo=pure('O2_g');aw,bw=pure('H2O_g');cross=(1-I(k))*(ao*aw).sqrt()
    return dict(T=T,P=P,R=R,ao=ao,aw=aw,across=cross,bo=bo,bw=bw,sqrt2=I(2).sqrt())


def mixture(x,p):
    a=p['ao']*x**2+2*p['across']*x*(1-x)+p['aw']*(1-x)**2
    b=p['bw']+(p['bo']-p['bw'])*x
    return a,b


def functional(xspan,wspan,p,mu,alternate=False,derivatives=True):
    x=J.variable(xspan,0);w=J.variable(wspan,1);a,b=mixture(x,p);B=p['P']*b/(p['R']*p['T']);C=a/(2*p['sqrt2']*b*p['R']*p['T']);e=w.exp();h=entropy(xspan)
    if alternate:
        z=1/(1+e)
        value=-(e/(1+e)).ln()-C*((1+(1+p['sqrt2'])*z)/(1+(1-p['sqrt2'])*z)).ln()+B*(1+e)-1-(B*(1+e)).ln()
    else:value=-B.ln()-w-C*((2+e+p['sqrt2'])/(2+e-p['sqrt2'])).ln()+B*(1+e)-1
    value=value-x*I(mu[0])-(1-x)*I(mu[1]);value.v=value.v+h
    if derivatives and D(0)<I(xspan).lo and I(xspan).hi<D(1):
        value.g[0]=value.g[0]+I(xspan).ln()-(1-I(xspan)).ln();value.h[0][0]=value.h[0][0]+1/I(xspan)+1/(1-I(xspan))
    return value


def box_from_path(path,domain):
    q=[F(domain[0]),F(domain[1]),F(domain[2]),F(domain[3])]
    for c in path:
        if c not in 'abcd':raise ValueError('unknown partition path symbol')
        j=0 if c in 'ab' else 2;mid=(q[j]+q[j+1])/2
        if c in 'ac':q[j+1]=mid
        else:q[j]=mid
    return q


def lower_bound(box,p,mu,guides,alternate=False):
    x0,x1,w0,w1=map(F,box);X=I(I(x0).lo,I(x1).hi);W=I(I(w0).lo,I(w1).hi)
    whole=functional(X,W,p,mu,alternate,True);answer=whole.v.lo;method='natural'
    if X.lo<=0 or X.hi>=1:return answer,method
    point=next(([F(x),F(w)] for x,w in guides if x0<=F(x)<=x1 and w0<=F(w)<=w1),[(x0+x1)/2,(w0+w1)/2])
    center=functional(I(point[0]),I(point[1]),p,mu,alternate,True);radius=[I(max(point[0]-x0,x1-point[0])),I(max(point[1]-w0,w1-point[1]))]
    linear=sum((I(v.maxabs())*r for v,r in zip(center.g,radius)),I(0));remainder=sum((I(whole.h[i][j].maxabs())*radius[i]*radius[j]/2 for i in range(2) for j in range(2)),I(0));taylor=(center.v-linear-remainder).lo
    if taylor>answer:answer,method=taylor,'Taylor'
    d0,d1=whole.h[0][0].lo,whole.h[1][1].lo;c=max(whole.h[0][1].maxabs(),whole.h[1][0].maxabs())
    if d0>0 and d1>0 and F(c)**2<F(d0)*F(d1):
        rho=(I(c).square()/(I(d0)*I(d1))).sqrt().hi
        if rho<1:
            m=[(1-I(rho))*I(d) for d in (d0,d1)];penalty=sum((I(v.maxabs()).square()/(2*a) for v,a in zip(center.g,m)),I(0));convex=(center.v-penalty).lo
            if convex>answer:answer,method=convex,'convex'
    return answer,method


def tails(p,mu,domain):
    bmin=min(p['bo'].lo,p['bw'].lo);bmax=max(p['bo'].hi,p['bw'].hi);Bmin=(p['P']*I(bmin)/(p['R']*p['T'])).lo;Bmax=(p['P']*I(bmax)/(p['R']*p['T'])).hi
    amax=max(p['ao'].hi,p['aw'].hi,p['across'].hi);Cmax=(I(amax)/(2*p['sqrt2']*I(bmin)*p['R']*p['T'])).hi
    L0=((2+p['sqrt2'])/(2-p['sqrt2'])).ln();K=-I(2).ln()-I(Bmax).ln()-I(Cmax)*L0+I(Bmin)-1-I(max(map(D,mu)))
    wl,wu=I(domain[2]),I(domain[3]);left=K-wl;right=K-wu+I(Bmin)*wu.exp();derivative=I(Bmin)*wu.exp()-1
    return dict(low_volume_lower=left.saved(),high_volume_lower=right.saved(),high_tail_derivative_lower=derivative.saved(),Bmin=str(Bmin),Bmax=str(Bmax),Cmax=str(Cmax),scope='All x in[0,1];w below/above the compact domain;analytic divergence/monotonic tail inequalities')


def certificate(p,mu,guides,protocol):
    domain=protocol['domain'];epsilon=F(protocol['epsilon_G_over_RT']);tail=tails(p,mu,domain);stack=[''];leaves=[];visited=0;pending=[]
    if any(F(tail[k][0])<0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower']):return dict(status='INDETERMINATE_TAIL',tail=tail,leaves=[],unresolved=[''],visited=0)
    while stack:
        if visited>=protocol['maximum_boxes']:
            pending.extend(stack);break
        path=stack.pop();box=box_from_path(path,domain);visited+=1
        lo,method=lower_bound(box,p,mu,guides,False);other,method2=lower_bound(box,p,mu,guides,True)
        if min(F(lo),F(other))>=-epsilon:
            leaves.append(dict(path=path,lower=str(lo),alternate_lower=str(other),method=method,alternate_method=method2));continue
        if len(path)>=protocol['maximum_depth']:
            pending.append(path);continue
        xwidth=box[1]-box[0];wwidth=(box[3]-box[2])/(F(domain[3])-F(domain[2]));chars='ab' if xwidth>=wwidth else 'cd';stack.extend([path+chars[1],path+chars[0]])
    return dict(status='CERTIFIED_EPSILON_PLANE' if not pending else 'INDETERMINATE_BUDGET',tail=tail,leaves=leaves,unresolved=pending,visited=visited,
                epsilon_G_over_RT=protocol['epsilon_G_over_RT'],domain=domain,scope='All binary compositions/all physical volumes under the frozen PR model and exact decimal plane;not empirical accuracy or exact coexistence')


def planes_and_guides(source,p):
    with localcontext(NEAR):
        x=D(source['solution']['liquid_O2_fraction']);phi=source['solution']['liquid']['ln_phi'];mu=[str((x.ln()+D(phi[1])).quantize(D('1e-40'))),str(((1-x).ln()+D(phi[2])).quantize(D('1e-40')))];guides=[];endpoints=[]
        for phase in ['liquid','vapor']:
            sol=source['solution'];q=D(sol[phase+'_O2_fraction']);_,b=mixture(J.variable(I(q),0),p);v=I(sol[phase]['v_m3_mol']);w=(v/b.v-1).ln();wm=NEAR.divide(NEAR.add(w.lo,w.hi),D(2));guides.append([str(q),str(wm)]);value=functional(I(q),w,p,mu,False,False).v
            endpoints.append(dict(phase=phase,O2_fraction=str(q),w_interval=w.saved(),plane_gap_G_over_RT=value.saved()))
        return mu,guides,endpoints
