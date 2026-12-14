"""Complete partition and alternate Helmholtz-functional certificate readback."""
from fractions import Fraction as F
from interval import I
import bounds as b


def partition(paths):
    tree={}
    for path in paths:
        node=tree
        for c in path:
            if 'leaf' in node:raise ValueError('leaf is a prefix of another cell')
            node=node.setdefault(c,{})
        if node:raise ValueError('duplicate or overlapping partition leaf')
        node['leaf']=True
    def visit(node):
        if node=={'leaf':True}:return 1
        if set(node) not in ({'a','b'},{'c','d'}):raise ValueError('incomplete or mixed-axis partition')
        return sum(visit(child) for child in node.values())
    return visit(tree)


def check_case(record,p,source,protocol):
    checks=0;errors=[];minimum=None
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    mu,guides,endpoints=b.planes_and_guides(source,p)
    gate(record['plane_exact']==mu and record['guides']==guides and record['endpoint_gaps']==endpoints,'source_plane_and_candidate_mapping')
    cert=record['certificate'];tail=b.tails(p,mu,protocol['domain']);gate(cert['tail']==tail,'analytic_tail_recalculation')
    if cert['status']!='INDETERMINATE_TAIL':gate(cert.get('domain')==protocol['domain'] and cert.get('epsilon_G_over_RT')==protocol['epsilon_G_over_RT'],'registered_domain_and_tolerance')
    leaves=cert['leaves'];pending=cert['unresolved'];paths=[x['path'] for x in leaves]+pending
    gate(cert['status'] in ('CERTIFIED_EPSILON_PLANE','INDETERMINATE_TAIL','INDETERMINATE_BUDGET'),'known_status')
    gate(0<=cert['visited']<=protocol['maximum_boxes'] and all(len(path)<=protocol['maximum_depth'] for path in paths),'registered_resource_bounds')
    try:gate(partition(paths)==len(paths),'complete_compact_domain_partition')
    except ValueError as exc:gate(False,'partition_refused:'+str(exc))
    epsilon=F(protocol['epsilon_G_over_RT'])
    for leaf in leaves:
        box=b.box_from_path(leaf['path'],protocol['domain'])
        primary,method=b.lower_bound(box,p,mu,guides,False);other,method2=b.lower_bound(box,p,mu,guides,True)
        gate(str(primary)==leaf['lower'] and str(other)==leaf['alternate_lower'],'leaf_bound_recalculation')
        gate(method==leaf['method'] and method2==leaf['alternate_method'],'leaf_method_recalculation')
        gate(min(F(primary),F(other))>=-epsilon,'accepted_leaf_supporting_plane')
        value=min(F(primary),F(other));minimum=value if minimum is None else min(minimum,value)
    certified=not pending and all(F(tail[k][0])>=0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower'])
    gate(cert['status']==('CERTIFIED_EPSILON_PLANE' if certified else cert['status']),'certificate_status_if_complete')
    if cert['status']=='CERTIFIED_EPSILON_PLANE':
        gate(certified,'no_unresolved_or_tail_gap');gate(cert['visited']==2*len(leaves)-1,'complete_tree_visit_count')
    gate(record['empirical_validation'] is False and record['exact_coexistence_certified'] is False,'no_physical_or_exact_promotion')
    upper=max(F(e['plane_gap_G_over_RT'][1]) for e in endpoints)
    if cert['status']=='CERTIFIED_EPSILON_PLANE':gate(F(record['candidate_global_gap_upper_G_over_RT'])>=epsilon+upper,'candidate_epsilon_optimality_upper')
    else:gate(record['candidate_global_gap_upper_G_over_RT'] is None,'no_global_gap_when_indeterminate')
    return dict(checks=checks,errors=errors,accepted_leaves=len(leaves),unresolved_cells=len(pending),minimum_recomputed_leaf_lower_exact=str(minimum) if minimum is not None else None,
                certified=certified,candidate_endpoint_upper_exact=str(upper),scope='Complete domain partition plus analytic tails and both algebraic functional bounds.Shared directed Decimal/interval jet trusted kernel is disclosed;not independent physical validation.')
