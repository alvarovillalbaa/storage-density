"""Boundary-valid curvature and monotone interval bounds for binary PR."""
from collections import deque
from fractions import Fraction as F
from parent import old,I,D,entropy

coefficients=old.coefficients
planes_and_guides=old.planes_and_guides
tails=old.tails
box_from_path=old.box_from_path


def span(lo,hi):return I(I(lo).lo,I(hi).hi)


def quadratic(c0,c1,c2,X):
    """Enclose interval-coefficient quadratic on a nonnegative rational interval."""
    left,right=F(X.lo),F(X.hi)
    if left<0:raise ValueError('nonnegative quadratic domain required')
    def extremes(side):
        a,b,c=(F(getattr(v,side)) for v in (c0,c1,c2))
        points=[left,right]
        if c:
            vertex=-b/(2*c)
            if left<=vertex<=right:points.append(vertex)
        return [a+b*x+c*x*x for x in points]
    return I(I(min(extremes('lo'))).lo,I(max(extremes('hi'))).hi)


def curvature(X):
    """Finite lower entropy curvature, including boundary-touching cells."""
    lo,hi=F(X.lo),F(X.hi)
    if not 0<=lo<=hi<=1:raise ValueError('composition domain')
    q=F(1,2) if lo<=F(1,2)<=hi else min([lo,hi],key=lambda x:abs(x-F(1,2)))
    if q in (0,1):return None
    return I(1/(q*(1-q))).lo


def entropy_gradient(X,residual):
    if X.lo==X.hi and X.lo in (0,1):return [None,None]
    lo=None if X.lo==0 else (I(X.lo).ln()-(1-I(X.lo)).ln()+residual).lo
    hi=None if X.hi==1 else (I(X.hi).ln()-(1-I(X.hi)).ln()+residual).hi
    return [lo,hi]


def state(X,W,p,mu,alternate=False):
    X,W=I(X),I(W)
    if alternate:
        out=old.functional(X,W,p,mu,False,False)
        a,b=old.mixture(X,p);B=p['P']*b/(p['R']*p['T']);C=a/(2*p['sqrt2']*b*p['R']*p['T']);e=W.exp();z=1/(1+e)
        alt=entropy(X)-(e/(1+e)).ln()-C*((1+(1+p['sqrt2'])*z)/(1+(1-p['sqrt2'])*z)).ln()+B*(1+e)-1-(B*(1+e)).ln()-X*I(mu[0])-(1-X)*I(mu[1])
        value=I(max(out.v.lo,alt.lo),min(out.v.hi,alt.hi));residual,g1=out.g[0],out.g[1]
        h00,h01,h10,h11=out.h[0][0],out.h[0][1],out.h[1][0],out.h[1][1]
    else:
        db=p['bo']-p['bw'];a0=p['aw'];a1=2*(p['across']-p['aw']);a2=p['ao']-2*p['across']+p['aw']
        a=quadratic(a0,a1,a2,X);b=p['bw']+db*X;rt=p['R']*p['T'];scale=2*p['sqrt2']*rt
        B=p['P']*b/rt;Bp=p['P']*db/rt;C=a/(scale*b)
        numerator=quadratic(a1*p['bw']-a0*db,2*a2*p['bw'],a2*db,X)
        Cp=numerator/(scale*b.square());K=a2*p['bw'].square()-a1*p['bw']*db+a0*db.square();Cpp=2*K/(scale*b**3)
        e=W.exp()
        def logratio(w):
            q=2+I(w).exp();return ((q+p['sqrt2'])/(q-p['sqrt2'])).ln()
        L=I(logratio(W.hi).lo,logratio(W.lo).hi)
        denominator=e.square()+4*e+2
        Lp=-2*p['sqrt2']*e/denominator
        Lpp=-2*p['sqrt2']*e*(2-e.square())/denominator.square()
        value=entropy(X)-B.ln()-W-C*L+B*(1+e)-1-X*I(mu[0])-(1-X)*I(mu[1])
        residual=-db/b-Cp*L+Bp*(1+e)-I(mu[0])+I(mu[1])
        g1=-1-C*Lp+B*e
        h00=(db/b).square()-Cpp*L;h01=-Cp*Lp+Bp*e;h10=h01;h11=-C*Lpp+B*e
    hmin=curvature(X)
    diagonal=[None if hmin is None else (h00+I(hmin)).lo,h11.lo]
    hfull=None
    if 0<X.lo and X.hi<1:
        hfull=h00+1/X+1/(1-X)
    gradient=[entropy_gradient(X,residual),[g1.lo,g1.hi]]
    h=entropy(X)
    scores=[((I(h.hi)-I(h.lo))+(X-I(X.lo))*I(residual.maxabs())).hi,((W-I(W.lo))*I(g1.maxabs())).hi]
    return dict(v=value,g=gradient,d=diagonal,h=[[hfull,h01],[h10,h11]],scores=scores)


def center_of(box,guides):
    x0,x1,w0,w1=box
    return next(([F(x),F(w)] for x,w in guides if x0<=F(x)<=x1 and w0<=F(w)<=w1 and (0<F(x)<1 or x0==x1)),[(x0+x1)/2,(w0+w1)/2])


def lower_bound(box,p,mu,guides,alternate=False):
    box=list(map(F,box));original=state(span(box[0],box[1]),span(box[2],box[3]),p,mu,alternate)
    answer=original['v'].lo;method='natural';reduced=box[:];faces=''
    for axis in range(2):
        if reduced[2*axis]==reduced[2*axis+1]:continue
        s=state(span(reduced[0],reduced[1]),span(reduced[2],reduced[3]),p,mu,alternate);lo,hi=s['g'][axis]
        if lo is not None and lo>=0:reduced[2*axis+1]=reduced[2*axis];faces+=str(axis)+'L'
        elif hi is not None and hi<=0:reduced[2*axis]=reduced[2*axis+1];faces+=str(axis)+'U'
    whole=state(span(reduced[0],reduced[1]),span(reduced[2],reduced[3]),p,mu,alternate)
    if whole['v'].lo>answer:answer,method=whole['v'].lo,'face'
    point=center_of(reduced,guides);center=state(I(point[0]),I(point[1]),p,mu,alternate)
    active=[j for j in range(2) if reduced[2*j]<reduced[2*j+1]]
    gm={j:max(abs(F(v)) for v in center['g'][j]) for j in active}
    penalty=None
    if len(active)==1:
        j=active[0];d=whole['d'][j]
        if d is not None and d>0:penalty=I(gm[j]).square()/(2*I(d))
    elif len(active)==2:
        d0,d1=whole['d'];c=max(whole['h'][0][1].maxabs(),whole['h'][1][0].maxabs())
        if d0 is not None and d0>0 and d1>0 and F(d0)*F(d1)>F(c)**2:
            determinant=I(d0)*I(d1)-I(c).square()
            if determinant.lo>0:penalty=(I(d1)*I(gm[0]).square()+2*I(c)*I(gm[0])*I(gm[1])+I(d0)*I(gm[1]).square())/(2*determinant)
    if penalty is not None:
        value=(center['v']-penalty).lo
        if value>answer:answer,method=value,'convex'
    if active and all(None not in whole['g'][j] for j in active):
        term=sum((I(*whole['g'][j])*I(I(reduced[2*j]-point[j]).lo,I(reduced[2*j+1]-point[j]).hi) for j in active),I(0));value=(center['v']+term).lo
        if value>answer:answer,method=value,'mean_value'
        if all(whole['h'][i][j] is not None for i in active for j in active):
            radius={j:I(max(point[j]-reduced[2*j],reduced[2*j+1]-point[j])) for j in active}
            linear=sum((I(gm[j])*radius[j] for j in active),I(0));rest=sum((I(whole['h'][i][j].maxabs())*radius[i]*radius[j]/2 for i in active for j in active),I(0));value=(center['v']-linear-rest).lo
            if value>answer:answer,method=value,'Taylor'
    return dict(lower=str(answer),method=method,faces=faces,probe=[str(v) for v in point],probe_value=center['v'].saved(),scores=[str(v) for v in original['scores']])


def certificate(p,mu,guides,protocol):
    domain=protocol['domain'];epsilon=F(protocol['epsilon_G_over_RT']);tail=tails(p,mu,domain);queue=deque(['']);leaves=[];pending=[];visited=0;witness=None
    tailpass=all(F(tail[k][0])>=0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower'])
    if tailpass:
        while queue and visited<protocol['maximum_boxes']:
            path=queue.popleft();box=box_from_path(path,domain);visited+=1
            primary=lower_bound(box,p,mu,guides,False);other=lower_bound(box,p,mu,guides,True)
            if min(F(primary['lower']),F(other['lower']))>=-epsilon:
                leaves.append(dict(path=path,lower=primary['lower'],alternate_lower=other['lower'],method=primary['method'],alternate_method=other['method'],faces=primary['faces'],alternate_faces=other['faces']));continue
            if F(primary['probe_value'][1])<-epsilon:
                q,w=map(F,primary['probe']);v=state(I(q),I(w),p,mu,True)['v']
                if F(v.hi)<-epsilon:
                    witness=dict(path=path,point=primary['probe'],primary_value=primary['probe_value'],alternate_value=v.saved());pending.append(path);break
            if len(path)>=protocol['maximum_depth']:pending.append(path);continue
            failing=[v for v in [primary,other] if F(v['lower'])<-epsilon]
            scores=[max(F(v['scores'][j]) for v in failing) for j in range(2)]
            for j in range(2):
                if all(str(j) in v['faces'] for v in failing):scores[j]=F(0)
            axis=0 if scores[0]>=scores[1] else 1
            if scores==[0,0]:axis=0 if box[1]-box[0]>=(box[3]-box[2])/(F(domain[3])-F(domain[2])) else 1
            chars='ab' if axis==0 else 'cd';queue.extend([path+chars[0],path+chars[1]])
    pending.extend(queue)
    status='INDETERMINATE_TAIL' if not tailpass else 'COUNTEREXAMPLE_TO_EPSILON_PLANE' if witness else 'INDETERMINATE_BUDGET' if pending else 'CERTIFIED_EPSILON_PLANE'
    return dict(status=status,tail=tail,leaves=leaves,unresolved=pending,visited=visited,witness=witness,epsilon_G_over_RT=protocol['epsilon_G_over_RT'],domain=domain,scope='Whole binary/all-volume model bound only if no unresolved cell and all analytic tails pass;not empirical or exact coexistence.')
