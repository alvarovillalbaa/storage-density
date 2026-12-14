"""Complete-domain certificate readback with strict claim and shape gates."""
from fractions import Fraction as F
from parent import module,I
import bounds as b

partition=module('en02_global_v1_partition','reference.py').partition
CASE_FIELDS={'observation_id','kij','plane_exact','guides','endpoint_gaps','certificate','candidate_global_gap_upper_G_over_RT','empirical_validation','exact_coexistence_certified'}
CERT_FIELDS={'status','tail','leaves','unresolved','visited','witness','epsilon_G_over_RT','domain','scope'}
LEAF_FIELDS={'path','lower','alternate_lower','method','alternate_method','faces','alternate_faces'}


def check_case(record,p,source,protocol):
    checks=0;errors=[];leaves=[];pending=[];minimum=None;certified=False
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    def result():return dict(checks=checks,errors=errors,accepted_leaves=len(leaves),unresolved_cells=len(pending),certified=certified,minimum_recomputed_leaf_lower_exact=str(minimum) if minimum is not None else None)
    gate(isinstance(record,dict) and set(record)==CASE_FIELDS,'case_shape')
    if errors:return result()
    gate(record['empirical_validation'] is False and record['exact_coexistence_certified'] is False,'no_physical_or_exact_promotion')
    cert=record['certificate'];gate(isinstance(cert,dict) and set(cert)==CERT_FIELDS,'certificate_shape')
    if errors:return result()
    gate(cert['domain']==protocol['domain'] and cert['epsilon_G_over_RT']==protocol['epsilon_G_over_RT'],'registered_domain_and_tolerance')
    gate(type(cert['visited']) is int and 0<=cert['visited']<=protocol['maximum_boxes'],'registered_visit_budget')
    gate(isinstance(cert['leaves'],list) and isinstance(cert['unresolved'],list),'partition_shape')
    if errors:return result()
    leaves,pending=cert['leaves'],cert['unresolved']
    gate(all(isinstance(v,dict) and set(v)==LEAF_FIELDS for v in leaves),'leaf_shape')
    if errors:return result()
    paths=[v['path'] for v in leaves]+pending
    gate(all(isinstance(path,str) and len(path)<=protocol['maximum_depth'] for path in paths),'registered_depth_budget')
    if errors:return result()
    try:gate(partition(paths)==len(paths),'complete_partition')
    except ValueError as exc:gate(False,'partition_refused:'+str(exc))
    if errors:return result()
    mu,guides,endpoints=b.planes_and_guides(source,p)
    gate(record['plane_exact']==mu and record['guides']==guides and record['endpoint_gaps']==endpoints,'source_plane_and_endpoints')
    tail=b.tails(p,mu,protocol['domain']);gate(cert['tail']==tail,'analytic_tail_readback')
    if errors:return result()
    tailpass=all(F(tail[k][0])>=0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower'])
    expected='INDETERMINATE_TAIL' if not tailpass else 'COUNTEREXAMPLE_TO_EPSILON_PLANE' if cert['witness'] is not None else 'INDETERMINATE_BUDGET' if pending else 'CERTIFIED_EPSILON_PLANE'
    gate(cert['status']==expected,'complete_and_honest_status')
    if expected=='CERTIFIED_EPSILON_PLANE':
        gate(cert['visited']==2*len(leaves)-1,'complete_tree_visit_count')
        upper=max(F(v['plane_gap_G_over_RT'][1]) for v in endpoints);gap=record['candidate_global_gap_upper_G_over_RT']
        gate(isinstance(gap,str) and F(gap)>=F(protocol['epsilon_G_over_RT'])+upper,'candidate_global_gap_upper')
    else:gate(record['candidate_global_gap_upper_G_over_RT'] is None,'no_gap_when_uncertified')
    if expected=='INDETERMINATE_TAIL':gate(not leaves and pending==[''] and cert['visited']==0 and cert['witness'] is None,'tail_failure_scope')
    if expected=='INDETERMINATE_BUDGET':gate(cert['visited']==protocol['maximum_boxes'] or any(len(path)==protocol['maximum_depth'] for path in pending),'actual_resource_limit')
    if errors:return result()
    epsilon=F(protocol['epsilon_G_over_RT'])
    if cert['witness'] is not None:
        w=cert['witness'];gate(isinstance(w,dict) and set(w)=={'path','point','primary_value','alternate_value'},'witness_shape')
        if errors:return result()
        gate(w['path'] in pending,'witness_in_pending_region')
        x0,x1,w0,w1=b.box_from_path(w['path'],protocol['domain']);x,y=map(F,w['point']);gate(x0<=x<=x1 and w0<=y<=w1,'witness_point_in_domain')
        for alternate,key in [(False,'primary_value'),(True,'alternate_value')]:
            value=b.state(I(x),I(y),p,mu,alternate)['v'];gate(value.saved()==w[key] and F(value.hi)<-epsilon,'negative_plane_witness_readback')
    for leaf in leaves:
        box=b.box_from_path(leaf['path'],protocol['domain'])
        a=b.lower_bound(box,p,mu,guides,False);c=b.lower_bound(box,p,mu,guides,True)
        gate(a['lower']==leaf['lower'] and c['lower']==leaf['alternate_lower'],'leaf_bound_readback')
        gate(a['method']==leaf['method'] and c['method']==leaf['alternate_method'] and a['faces']==leaf['faces'] and c['faces']==leaf['alternate_faces'],'leaf_derivation_readback')
        lower=min(F(a['lower']),F(c['lower']));gate(lower>=-epsilon,'both_channels_support_plane');minimum=lower if minimum is None else min(minimum,lower)
    certified=expected=='CERTIFIED_EPSILON_PLANE' and not errors
    return result()
