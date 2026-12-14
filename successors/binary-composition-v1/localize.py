"""Anchored interval localization and exact phase-pair theorem predicates."""
from collections import deque
from fractions import Fraction as F
from upstream import previous as v2,I


def quadratic_minimum(m,g,lo,hi):
    m,lo,hi=map(F,[m,lo,hi]);g0,g1=map(F,g)
    if m<=0 or lo>hi or g0>g1:raise ValueError('invalid quadratic enclosure')
    values=[]
    for a,b,slope in [(lo,min(hi,F(0)),g1),(max(lo,F(0)),hi,g0)]:
        if a>b:continue
        points=[a,b];vertex=-slope/m
        if a<=vertex<=b:points.append(vertex)
        values.extend(slope*x+m*x*x/2 for x in points)
    return min(values)


def coercivity(state):
    d0,d1=state['d'];c=max(state['h'][0][1].maxabs(),state['h'][1][0].maxabs())
    if d0 is None or d0<=0 or d1<=0 or F(d0)*F(d1)<=F(c)**2:return None
    rho=I(0).hi if c==0 else (I(c).square()/(I(d0)*I(d1))).sqrt().hi
    if rho>=1:return None
    m=[((1-I(rho))*I(d)).lo for d in [d0,d1]]
    if min(m)<=0:return None
    return dict(diagonal_lower=[str(d0),str(d1)],mixed_absolute_upper=str(c),rho_upper=str(rho),m_lower=[str(v) for v in m])


def anchored_bound(box,point,center,whole):
    proof=coercivity(whole)
    if proof is None:return None
    if any(None in g for g in center['g']):raise ValueError('anchor must have bounded gradient')
    total=sum((quadratic_minimum(proof['m_lower'][j],center['g'][j],box[2*j]-point[j],box[2*j+1]-point[j]) for j in range(2)),F(0))
    return dict(lower=str((I(center['v'].lo)+I(total)).lo),curvature=proof,anchor_value=center['v'].saved(),anchor_gradient=[[str(v) for v in g] for g in center['g']])


def geometry(parent,protocol):
    domain=protocol['domain']
    if parent['certificate']['domain']!=domain:raise ValueError('parent domain differs')
    cores=[]
    for phase,guide in enumerate(parent['guides']):
        point=list(map(F,guide));matches=[]
        for leaf in parent['certificate']['leaves']:
            box=v2.box_from_path(leaf['path'],domain)
            if box[0]<point[0]<box[1] and box[2]<point[1]<box[3]:matches.append((leaf,box))
        if len(matches)!=1:raise ValueError('guide has no unique interior parent leaf')
        leaf,box=matches[0]
        if leaf['method']!='convex' or leaf['alternate_method']!='convex' or leaf['faces'] or leaf['alternate_faces']:raise ValueError('parent guide leaf is not convex and face-free')
        rx=min(point[0]*F(protocol['relative_composition_radius']),F(protocol['parent_margin_fraction'])*min(point[0]-box[0],box[1]-point[0]));rw=min(F(protocol['w_radius']),F(protocol['parent_margin_fraction'])*min(point[1]-box[2],box[3]-point[1]))
        if min(rx,rw)<=0:raise ValueError('core radius is nonpositive')
        core=[point[0]-rx,point[0]+rx,point[1]-rw,point[1]+rw]
        cores.append(dict(phase=phase,parent=leaf['path'],anchor=[str(v) for v in point],box=[str(v) for v in core],x_radius_exact=str(rx),w_radius_exact=str(rw),relative_x_radius_exact=str(rx/point[0])))
    if cores[0]['parent']==cores[1]['parent'] or F(cores[0]['box'][1])>=F(cores[1]['box'][0]):raise ValueError('cores do not have disjoint ordered compositions')
    return cores


def roots(parent,cores,domain):
    byparent={c['parent']:c for c in cores};out={}
    for leaf in parent['certificate']['leaves']:
        p=leaf['path'];box=v2.box_from_path(p,domain)
        if p not in byparent:out[p,'whole']=box;continue
        core=list(map(F,byparent[p]['box']));xs=[box[0],core[0],core[1],box[1]];ws=[box[2],core[2],core[3],box[3]]
        for i in range(3):
            for j in range(3):out[p,str(i)+':'+str(j)]=[xs[i],xs[i+1],ws[j],ws[j+1]]
    return out


def compactness(p,mu,protocol):
    tail=v2.tails(p,mu,protocol['domain']);b0,b1=tail['Bmin'],tail['Bmax'];wlo=(-I(b1).ln()).lo;whi=(-I(b0).ln()).hi;upper=(I(b1)-I(min(map(F,mu)))).hi
    lower=min(F(tail[k][0]) for k in ['low_volume_lower','high_volume_lower']);nonnegative=all(p[k].lo>=0 for k in ['ao','aw','across']);positive=all(p[k].lo>0 for k in ['bo','bw','R','T','P'])
    proved=nonnegative and positive and F(protocol['domain'][2])<=F(wlo)<=F(whi)<=F(protocol['domain'][3]) and lower>F(upper) and F(tail['high_tail_derivative_lower'][0])>=0 and lower>=F(protocol['exterior_threshold'])
    return dict(proved=proved,tail_lower_exact=str(lower),uniform_trial_upper=str(upper),uniform_trial_w_interval=[str(wlo),str(whi)],positive_model_constants=positive,nonnegative_attraction=nonnegative,analytic_tail=tail)


class Context:
    def __init__(self,p,parent,cores,oracle=None,fallback=None):
        self.p=p;self.mu=parent['plane_exact'];self.guides=parent['guides'];self.points=[list(map(F,c['anchor'])) for c in cores];self.oracle=v2.state if oracle is None else oracle;self.fallback=v2.lower_bound if fallback is None else fallback
        self.anchors=[[self.oracle(I(q),I(w),p,self.mu,alt) for alt in [False,True]] for q,w in self.points]
    def state(self,box,alt):return self.oracle(v2.span(box[0],box[1]),v2.span(box[2],box[3]),self.p,self.mu,alt)
    def anchor(self,box,index,alt):
        point=self.points[index];hull=[min(box[0],point[0]),max(box[1],point[0]),min(box[2],point[1]),max(box[3],point[1])]
        return anchored_bound(box,point,self.anchors[index][int(alt)],self.state(hull,alt))
    def outside(self,box,threshold):
        answers=[];fallbacks=[]
        for alt in [False,True]:
            s=self.state(box,alt);best=dict(lower=str(s['v'].lo),route='natural');fallback=None
            if F(best['lower'])<threshold:
                for index in range(2):
                    bound=self.anchor(box,index,alt)
                    if bound is not None and F(bound['lower'])>F(best['lower']):best=dict(lower=bound['lower'],route='anchor'+str(index),proof=bound)
            if F(best['lower'])<threshold:
                fallback=self.fallback(box,self.p,self.mu,self.guides,alt)
                if F(fallback['lower'])>F(best['lower']):best=dict(lower=fallback['lower'],route='v2:'+fallback['method']+':'+fallback['faces'])
            answers.append(best);fallbacks.append(fallback)
        return answers,fallbacks


def derive(cores,lower,upper,threshold,beta0,compact,core_proofs):
    L,U,d,beta0=map(F,[lower,upper,threshold,beta0]);errors=[]
    def gate(ok,label):
        if not ok:errors.append(label)
    l0,l1=map(F,cores[0]['box'][:2]);v0,v1=map(F,cores[1]['box'][:2]);q0,q1=(F(c['anchor'][0]) for c in cores);z=(q0+q1)/2
    gate(compact['proved'] is True,'compact_model_minimum');gate(F(compact['tail_lower_exact'])>=d,'exterior_tails');gate(0<l0<l1<z<v0<v1<1,'ordered_interior_cores');gate(L<=U and L<d,'valid_energy_bounds');gate(0<beta0<F(1,2),'phase_weight_threshold')
    gate(len(core_proofs)==2 and all(len(pair)==2 for pair in core_proofs) and all(all(F(m)>0 for m in proof['curvature']['m_lower']) for pair in core_proofs for proof in pair),'strict_core_convexity')
    if errors:return dict(status='INDETERMINATE_THEOREM',errors=errors,model_phase_pair_enclosed=False)
    outside=min(F(1),(U-L)/(d-L));M=L+(U-L)/beta0;S=M+(M-L)/(v0-l1)
    gate(outside<beta0,'outside_weight_below_phase_threshold');gate(z>beta0+(1-beta0)*l1,'heavy_liquid_cannot_match_bulk');gate(z<(1-beta0)*v0,'heavy_vapor_cannot_match_bulk');gate(S<d,'support_line_below_exterior')
    if errors:return dict(status='INDETERMINATE_THEOREM',errors=errors,model_phase_pair_enclosed=False,outside_mole_fraction_upper_exact=str(outside),support_line_upper_exact=str(S))
    vapor=[(z-l1)/(v1-l1),(z-l0)/(v0-l0)];proxy=[q0/l1,q0/l0]
    return dict(status='VERIFIED_MODEL_PHASE_PAIR_CONDITIONS',errors=[],model_phase_pair_enclosed=True,model_phase_pair_unique=True,global_plane_lower_exact=str(L),feasible_trial_upper_exact=str(U),candidate_global_gap_upper_exact=str(U-L),bulk_composition_exact=str(z),guaranteed_coexistence_bulk_interval_exact=[str(l1),str(v0)],outside_mole_fraction_upper_exact=str(outside),minimum_two_phase_mole_weight_exact=str(beta0),contact_value_upper_exact=str(M),support_line_upper_exact=str(S),liquid_O2_interval_exact=[str(l0),str(l1)],vapor_O2_interval_exact=[str(v0),str(v1)],vapor_mole_weight_interval_exact=[str(v) for v in vapor],inverse_liquid_composition_proxy_ratio_exact=[str(v) for v in proxy],physical_Henry_error_bounded=False,exact_point_values_reported=False,observed_phase_amounts_inferred=False)


def certificate(p,parent,protocol,oracle=None,fallback=None,compact_proof=None,trial_upper=None):
    cores=geometry(parent,protocol);seed=roots(parent,cores,protocol['domain']);ctx=Context(p,parent,cores,oracle,fallback);core_keys={(c['parent'],'1:1'):i for i,c in enumerate(cores)};parentmap={l['path']:l for l in parent['certificate']['leaves']};threshold=F(protocol['exterior_threshold'])
    core_proofs=[]
    for i,c in enumerate(cores):
        proofs=[ctx.anchor(list(map(F,c['box'])),i,alt) for alt in [False,True]]
        if any(v is None for v in proofs):raise ValueError('core convexity not admitted')
        core_proofs.append(proofs)
    compact=compactness(p,parent['plane_exact'],protocol) if compact_proof is None else compact_proof
    U=max(F(v['plane_gap_G_over_RT'][1]) for v in parent['endpoint_gaps']) if trial_upper is None else F(trial_upper)
    queue=deque((key[0],key[1],'') for key in seed);leaves=[];pending=[];visited=0;inherited=0;fresh=0;witness=None
    while queue and visited<protocol['maximum_cells']:
        name,tile,path=queue.popleft();visited+=1;box=v2.box_from_path(path,seed[name,tile]);key=name,tile
        if key in core_keys:
            i=core_keys[key]
            if path:raise ValueError('core is not subdivided')
            values=[dict(lower=v['lower'],route='core_anchor'+str(i)) for v in core_proofs[i]];kind='core'
        elif tile=='whole' and not path and min(F(parentmap[name][k]) for k in ['lower','alternate_lower'])>=threshold:
            values=[dict(lower=parentmap[name]['lower'],route='inherited_v2'),dict(lower=parentmap[name]['alternate_lower'],route='inherited_v2')];kind='inherited';inherited+=1
        else:
            fresh+=1;values,fb=ctx.outside(box,threshold);kind='excluded'
            if min(F(v['lower']) for v in values)<threshold:
                point=v2.center_of(box,parent['guides']);a=ctx.oracle(I(point[0]),I(point[1]),p,parent['plane_exact'],False)['v'];b=ctx.oracle(I(point[0]),I(point[1]),p,parent['plane_exact'],True)['v']
                if max(F(a.hi),F(b.hi))<threshold:
                    witness=dict(parent=name,tile=tile,path=path,point=[str(v) for v in point],primary_value=a.saved(),reference_value=b.saved());pending.append(dict(parent=name,tile=tile,path=path));break
                if len(path)>=protocol['maximum_depth']:pending.append(dict(parent=name,tile=tile,path=path));continue
                failing=[f for v,f in zip(values,fb) if F(v['lower'])<threshold and f is not None]
                scores=[max((F(v['scores'][j]) for v in failing),default=F(0)) for j in range(2)]
                axis=0 if scores[0]>=scores[1] else 1
                if scores==[0,0]:axis=0 if (box[1]-box[0])/(seed[key][1]-seed[key][0])>=(box[3]-box[2])/(seed[key][3]-seed[key][2]) else 1
                chars='ab' if axis==0 else 'cd';queue.extend([(name,tile,path+chars[0]),(name,tile,path+chars[1])]);continue
        leaves.append(dict(parent=name,tile=tile,path=path,kind=kind,primary_lower=values[0]['lower'],reference_lower=values[1]['lower'],primary_route=values[0]['route'],reference_route=values[1]['route']))
    pending.extend(dict(parent=n,tile=t,path=p) for n,t,p in queue)
    theorem=None
    if not pending:
        lower=min([F(0),F(compact['tail_lower_exact'])]+[F(l[k]) for l in leaves for k in ['primary_lower','reference_lower']]);theorem=derive(cores,lower,U,threshold,protocol['minimum_phase_mole_weight'],compact,core_proofs)
    status='COUNTEREXAMPLE_TO_REGISTERED_EXTERIOR' if witness else 'INDETERMINATE_PARTITION' if pending else 'CERTIFIED_MODEL_PHASE_PAIR' if theorem['model_phase_pair_enclosed'] else 'INDETERMINATE_THEOREM'
    return dict(status=status,cores=cores,core_proofs=core_proofs,compactness=compact,leaves=leaves,unresolved=pending,considered_cells=visited,inherited_exclusions=inherited,fresh_exterior_evaluations=fresh,seed_roots=len(seed),witness=witness,theorem=theorem,scope='Derived finite-phase PR model enclosure on exposed inputs;not physical validation or exact point values.')
