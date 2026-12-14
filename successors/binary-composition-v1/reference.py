"""Numerical readback plus independent rational theorem and quadratic checks."""
from fractions import Fraction as F
from upstream import I,partition
import localize as l

FIELDS={'status','cores','core_proofs','compactness','leaves','unresolved','considered_cells','inherited_exclusions','fresh_exterior_evaluations','seed_roots','witness','theorem','scope'}
LEAF_FIELDS={'parent','tile','path','kind','primary_lower','reference_lower','primary_route','reference_route'}


def rational_quadratic(m,g,a,b):
    m,a,b=map(F,[m,a,b]);values=[]
    for slope in map(F,g):
        candidates=[a,b];vertex=-slope/m
        if a<=vertex<=b:candidates.append(vertex)
        values.extend(slope*t+m*t*t/2 for t in candidates)
    return min(values)


def anchor_checks(proof,box,point):
    d0,d1=map(F,proof['curvature']['diagonal_lower']);m0,m1=map(F,proof['curvature']['m_lower']);c=F(proof['curvature']['mixed_absolute_upper']);errors=[]
    if not (m0>0 and m1>0 and d0>=m0 and d1>=m1 and (d0-m0)*(d1-m1)>=c*c):errors.append('rational_diagonal_coercivity')
    q=sum((rational_quadratic(m,g,box[2*j]-point[j],box[2*j+1]-point[j]) for j,(m,g) in enumerate(zip([m0,m1],proof['anchor_gradient']))),F(0))
    if F(proof['lower'])>F(proof['anchor_value'][0])+q:errors.append('independent_box_quadratic_lower')
    return errors


def theorem_expected(cores,L,U,delta,beta,compact,proofs):
    L,U,delta,beta=map(F,[L,U,delta,beta]);a,b=map(F,cores[0]['box'][:2]);c,d=map(F,cores[1]['box'][:2]);q0,q1=(F(v['anchor'][0]) for v in cores);z=(q0+q1)/2
    basic=compact['proved'] is True and F(compact['tail_lower_exact'])>=delta and 0<a<b<z<c<d<1 and L<=U and L<delta and 0<beta<F(1,2) and len(proofs)==2 and all(len(pair)==2 for pair in proofs) and all(all(F(v)>0 for v in p['curvature']['m_lower']) for pair in proofs for p in pair)
    if not basic:return None
    outside=min(F(1),(U-L)/(delta-L));M=(U-(1-beta)*L)/beta;S=(1+1/(c-b))*M-L/(c-b)
    if not (outside<beta and z>beta+(1-beta)*b and z<(1-beta)*c and S<delta):return None
    result=dict(status='VERIFIED_MODEL_PHASE_PAIR_CONDITIONS',errors=[],model_phase_pair_enclosed=True,model_phase_pair_unique=True,global_plane_lower_exact=str(L),feasible_trial_upper_exact=str(U),candidate_global_gap_upper_exact=str(U-L),bulk_composition_exact=str(z),guaranteed_coexistence_bulk_interval_exact=[str(b),str(c)],outside_mole_fraction_upper_exact=str(outside),minimum_two_phase_mole_weight_exact=str(beta),contact_value_upper_exact=str(M),support_line_upper_exact=str(S),liquid_O2_interval_exact=[str(a),str(b)],vapor_O2_interval_exact=[str(c),str(d)],vapor_mole_weight_interval_exact=[str((z-b)/(d-b)),str((z-a)/(c-a))],inverse_liquid_composition_proxy_ratio_exact=[str(q0/b),str(q0/a)],physical_Henry_error_bounded=False,exact_point_values_reported=False,observed_phase_amounts_inferred=False)
    return result


def check(cert,p,parent,protocol,oracle=None,fallback=None,compact_proof=None,trial_upper=None):
    checks=0;errors=[];verified=False;inherited=0;fresh=0
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    def result():return dict(checks=checks,errors=errors,model_phase_pair_verified=verified,inherited_leaf_claims_checked=inherited,fresh_leaf_claims_recomputed=fresh)
    gate(isinstance(cert,dict) and set(cert)==FIELDS,'certificate_shape')
    if errors:return result()
    cores=l.geometry(parent,protocol);gate(cert['cores']==cores,'source_core_geometry');ctx=l.Context(p,parent,cores,oracle,fallback);seed=l.roots(parent,cores,protocol['domain']);corekeys={(c['parent'],'1:1'):i for i,c in enumerate(cores)};parentmap={v['path']:v for v in parent['certificate']['leaves']};threshold=F(protocol['exterior_threshold'])
    proofs=[[ctx.anchor(list(map(F,c['box'])),i,alt) for alt in [False,True]] for i,c in enumerate(cores)];gate(all(v is not None for pair in proofs for v in pair) and cert['core_proofs']==proofs,'core_curvature_readback')
    compact=l.compactness(p,parent['plane_exact'],protocol) if compact_proof is None else compact_proof;gate(cert['compactness']==compact,'compactness_readback')
    gate(cert['seed_roots']==len(seed) and type(cert['considered_cells']) is int and 0<=cert['considered_cells']<=protocol['maximum_cells'],'registered_resource_budget')
    leaves,pending=cert['leaves'],cert['unresolved'];gate(isinstance(leaves,list) and isinstance(pending,list),'partition_shape')
    if errors:return result()
    gate(all(isinstance(v,dict) and set(v)==LEAF_FIELDS for v in leaves) and all(isinstance(v,dict) and set(v)=={'parent','tile','path'} for v in pending),'cell_shapes')
    if errors:return result()
    groups={key:[] for key in seed}
    for node in leaves+pending:
        key=node['parent'],node['tile'];gate(key in seed and isinstance(node['path'],str) and len(node['path'])<=protocol['maximum_depth'],'registered_cell_geometry')
        if key in groups:groups[key].append(node['path'])
    if errors:return result()
    for key,paths in groups.items():
        try:gate(partition(paths)==len(paths),'complete_root_partition')
        except ValueError as exc:gate(False,'partition_refused:'+str(exc))
    if errors:return result()
    for i,c in enumerate(cores):
        for proof in proofs[i]:
            e=anchor_checks(proof,list(map(F,c['box'])),list(map(F,c['anchor'])));gate(not e,'core_independent_rational_checks:'+','.join(e))
    for leaf in leaves:
        key=leaf['parent'],leaf['tile'];box=l.v2.box_from_path(leaf['path'],seed[key]);kind=leaf['kind']
        if key in corekeys:
            i=corekeys[key];gate(kind=='core' and leaf['path']=='','core_not_reclassified');values=[dict(lower=v['lower'],route='core_anchor'+str(i)) for v in proofs[i]]
        elif kind=='inherited':
            gate(leaf['tile']=='whole' and leaf['path']=='' and leaf['parent'] not in {c['parent'] for c in cores},'inherited_scope');v=parentmap[leaf['parent']];values=[dict(lower=v['lower'],route='inherited_v2'),dict(lower=v['alternate_lower'],route='inherited_v2')];inherited+=1
        else:
            gate(kind=='excluded','exterior_kind');values,_=ctx.outside(box,threshold);fresh+=1
            for alt,value in enumerate(values):
                if value['route'].startswith('anchor'):
                    index=int(value['route'][-1]);e=anchor_checks(value['proof'],box,ctx.points[index]);gate(not e,'fresh_independent_rational_checks:'+','.join(e))
        gate(leaf['primary_lower']==values[0]['lower'] and leaf['reference_lower']==values[1]['lower'],'cell_lower_readback');gate(leaf['primary_route']==values[0]['route'] and leaf['reference_route']==values[1]['route'],'cell_derivation_readback')
        if kind!='core':gate(min(F(v['lower']) for v in values)>=threshold,'strict_sublevel_exterior')
    gate(cert['inherited_exclusions']==inherited,'inherited_count')
    if not pending:
        gate(cert['considered_cells']==2*len(leaves)-len(seed),'complete_forest_visit_count');gate(cert['fresh_exterior_evaluations']==cert['considered_cells']-inherited-2,'fresh_visit_count')
    witness=cert['witness']
    if witness is not None:
        key=witness['parent'],witness['tile'];gate(key in seed and key not in corekeys and dict(parent=key[0],tile=key[1],path=witness['path']) in pending,'witness_pending_exterior')
        box=l.v2.box_from_path(witness['path'],seed[key]);q,w=map(F,witness['point']);gate(box[0]<=q<=box[1] and box[2]<=w<=box[3],'witness_in_box')
        for alt,name in [(False,'primary_value'),(True,'reference_value')]:
            v=ctx.oracle(I(q),I(w),p,parent['plane_exact'],alt)['v'];gate(v.saved()==witness[name] and F(v.hi)<threshold,'exterior_counterexample_readback')
    if pending:
        gate(cert['theorem'] is None,'no_theorem_on_incomplete_partition');gate(cert['status']==('COUNTEREXAMPLE_TO_REGISTERED_EXTERIOR' if witness else 'INDETERMINATE_PARTITION'),'incomplete_status')
    else:
        gate(witness is None,'no_witness_in_complete_certificate');L=min([F(0),F(compact['tail_lower_exact'])]+[F(v[k]) for v in leaves for k in ['primary_lower','reference_lower']]);U=max(F(v['plane_gap_G_over_RT'][1]) for v in parent['endpoint_gaps']) if trial_upper is None else F(trial_upper)
        expected=theorem_expected(cores,L,U,threshold,protocol['minimum_phase_mole_weight'],compact,proofs)
        if expected is None:gate(cert['status']=='INDETERMINATE_THEOREM' and cert['theorem'].get('model_phase_pair_enclosed') is False,'theorem_not_promoted')
        else:
            flags=['model_phase_pair_enclosed','model_phase_pair_unique','physical_Henry_error_bounded','exact_point_values_reported','observed_phase_amounts_inferred']
            gate(cert['status']=='CERTIFIED_MODEL_PHASE_PAIR' and cert['theorem']==expected and all(type(cert['theorem'][k]) is bool for k in flags),'independent_exact_phase_theorem');verified=not errors
    return result()
