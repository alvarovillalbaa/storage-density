"""Bracket ten complementary pairs and compare every inherited grid role."""
from collections import Counter
from fractions import Fraction as Q

import bounds
import record


def relation(b, interval):
    low,high = map(Q,interval)
    if b < low:
        return 'STRICTLY_BELOW'
    if b > high:
        return 'STRICTLY_ABOVE'
    return 'ON_OR_INSIDE'


def run(pin, p):
    views, grid, guards, pairs = record.source(p)
    proposals = record.load(record.HERE/'proposals.json')['profiles']
    record.need(set(proposals) == {a['view_id'] for a,_ in pairs},'one proposal per pair')
    proof, pair_for_view = [], {}
    for a,b in pairs:
        w,m = Q(a['w']),Q(a['mean'])
        first,second = (tuple(map(Q,v['inherited_interval'])) for v in (a,b))
        inherited = max(first[0],second[0]),min(first[1],second[1])
        keys = [a['view_id'],b['view_id']]
        knots = proposals[keys[0]]['knots']
        lower = bounds.witness(w,m,knots,p)
        top, kappa, form = bounds.upper(w,m,p['upper_decimal_places'])
        interval = max(inherited[0],lower['lower']),min(inherited[1],top)
        record.need(inherited[0] <= interval[0] < interval[1] <= inherited[1] and all(x > 0 for x in form),
                    'strict validated interval')
        cell = {'views':keys,'interaction':w,'lower_mean':m,'prior_common_interval':inherited,
                'refined_interval':interval,'upper':top,'kappa_enclosure':kappa,'positive_form_diagonals_and_determinant':form,
                'lower_witness':lower,'knots_sha256':record.digest(knots)}
        proof.append(cell)
        pair_for_view.update({key:cell for key in keys})
    output_views = []
    for view in views:
        pair = pair_for_view.get(view['view_id'])
        output_views.append({**view,'pair_lower_mean_view':pair['views'][0] if pair else None,
                             'critical_interval':pair['refined_interval'] if pair else view['inherited_interval']})
    output_grid = []
    source_intervals = {view['view_id']:view['inherited_interval'] for view in views}
    for state in grid:
        case = state['case_id']
        pair = pair_for_view.get(state['view_id'])
        row = {'case_id':case,'view_id':state['view_id'],'b':state['b'],'source_grid_sha256':record.digest(state),
               'parent_status':state['parent_status'],'prior_coupled_global_gate':state['coupled_global_gate'],
               'prior_exact_uniform':guards[case]['uniform_unique'] if case in guards else None,
               'prior_relation':None,'refined_relation':None}
        if pair:
            row['prior_relation'] = relation(Q(state['b']),source_intervals[state['view_id']])
            row['refined_relation'] = relation(Q(state['b']),pair['refined_interval'])
        output_grid.append(row)
    revised = [x for x in output_grid if x['refined_relation'] and x['refined_relation'] != x['prior_relation']]
    counts = {'views':len(views),'grid_roles':len(grid),'complementary_pairs':len(proof),
              'coexistence_roles':len(pair_for_view),'profile_segments':sum(len(v['knots'])-1 for v in proposals.values()),
              'strictly_raised_lower_pairs':sum(v['refined_interval'][0] > v['prior_common_interval'][0] for v in proof),
              'strictly_lowered_upper_pairs':sum(v['refined_interval'][1] < v['prior_common_interval'][1] for v in proof),
              'refined_grid_relations':dict(Counter(v['refined_relation'] for v in output_grid if v['refined_relation'])),
              'new_grid_relations':dict(Counter(v['refined_relation'] for v in revised))}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_pins':record.PINS,'counts':counts,
            'pairs':proof,'views':output_views,'grid':output_grid,'units':p['units'],'limits':p['limits'],
            'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
