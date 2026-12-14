"""Recompute each certificate by cosine moments and rational interpolation."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import comb

import record


def match(actual, expected, message):
    record.need(record.encoded(actual) == record.encoded(expected), message)


def analytic(m, b):
    t_mean, t_squared_mean = Q(1,5), Q(1,15)
    d = (1-t_mean**2/t_squared_mean)*(2*m-1)**2
    fourth = 32*(1+3*d)/(1-d)**3
    third = (2*m-1)/(m*(1-m))**2
    return {'entropy_quartic_lower': fourth/24, 'cubic_derivative': third,
            'global_quartic_margin': fourth/24-third**2/(48*b)}


def lower_entropy(m, terms):
    # Expand in the signed variable 2*c-1 to keep this independent of the study.
    p = [sum(Q(comb(2*j,k)*2**k, 2*j*(2*j-1))*(2*m-1)**(2*j-k)
             for j in range(1,terms+1) if 2*j >= k) for k in range(2*terms+1)]
    third = (2*m-1)/(m*(1-m))**2
    curvature = 2*p[2]-4+abs(third-6*p[3])
    return [Q(0)]*3+[third/6]+p[4:], curvature


def value_at(a, b, r, s, p, cost):
    basis = [Q(1),a*r,a*s]
    residual = [Q(0)]*(3*(len(p)-2)+1)
    residual[2], residual[3] = 3*b*r, 8*b*s
    energy = (3*b*r*r+8*b*s*s)/4+p[3]*(3*r/4+3*a*r*s/2)
    # cos(i*x) cos(j*x) = (cos((i+j)*x)+cos((i-j)*x))/2.
    power = [Q(1)]
    for j in range(1,len(p)):
        product = [Q(0)]*(len(power)+3)
        for i,u in enumerate(power):
            if u:
                for k,v in enumerate(basis,1):
                    product[i+k] += u*v/2
                    product[abs(i-k)] += u*v/2
        power = product
        if 2 <= j < len(p)-1:
            weight = (j+1)*p[j+1]*a**(j-2)
            for i in range(2,len(power)):
                residual[i] += weight*power[i]
        if j >= 4:
            energy += p[j]*a**(j-4)*power[0]
    return energy-sum(residual[i]**2/(4*(b*(i*i-1)-cost)) for i in range(2,len(residual)))


@cache
def interpolation_lower(m, b, r, s, terms, lo, hi, n):
    p, cost = lower_entropy(m, terms)
    record.need(3*b > cost, 'independent strict higher-mode curvature')
    values = [value_at(lo+(hi-lo)*i/n,b,r,s,p,cost) for i in range(n+1)]
    difference_row, binomial, power = values, [Q(1)], [Q(0)]*(n+1)
    for degree in range(n+1):
        for i, term in enumerate(binomial):
            power[i] += difference_row[0]*term
        difference_row = [y-x for x,y in zip(difference_row,difference_row[1:])]
        polynomial = [Q(0)]*(len(binomial)+1)
        for i, v in enumerate(binomial):
            polynomial[i] -= degree*v/(degree+1)
            polynomial[i+1] += n*v/(degree+1)
        binomial = polynomial
    # x^j is the Bernstein mean of C(K,j)/C(n,j) for K~Bin(n,x).
    values = [sum(power[j]*Q(comb(i,j),comb(n,j)) for j in range(i+1)) for i in range(n+1)]
    return min(values), cost


def check_cells(cells, m, b, terms, proposals, protocol):
    n = protocol['bernstein_degree']
    floor = Q(protocol['positivity_floor'])
    record.need(n >= 8*terms-8, 'independent degree bound')
    plan = [(2*m*i/len(proposals), 2*m*(i+1)/len(proposals)) for i in range(len(proposals))]
    result = []
    for cell, (left,right), (r,s) in zip(cells,plan,proposals,strict=True):
        match(cell['a'], [left,right], 'full amplitude cover')
        match(cell['proposal'], [r,s], 'registered scaled proposal')
        record.need(right+right**2*(abs(r)+abs(s)) <= 1, 'independent trial bound')
        steps = cell['subintervals']
        record.need(0 < len(steps) <= 2**protocol['max_interval_splits'], 'interval budget')
        for item in steps:
            lo,hi = map(Q,item['a'])
            record.need(lo == left and lo < hi <= right, 'gap-free interval cover')
            value,cost = interpolation_lower(m,b,r,s,terms,lo,hi,n)
            positive = value >= floor
            match(item, {'a':[lo,hi], 'positive':positive, 'lower_times_million': (value*10**6)//1},
                  'independent Bernstein lower')
            record.need(Q(cell['curvature_cost']) == cost, 'independent curvature identity')
            result.append(positive)
            left = hi
        record.need(left == right, 'closed interval cover')
    return result


def evaluate(result, pin, study_sha, protocol):
    parent, states = record.sources(protocol)
    terms, proposals = record.candidates()
    for key, value in record.header(pin,protocol).items():
        match(result[key],value,'frozen result header')
    record.need(result['inherited_grid_sha256'] == record.digest(states) and
                result['inherited_views_sha256'] == record.digest(parent), 'complete source ledgers')
    counts, methods = Counter(), Counter()
    targets, leaves = {}, []
    for entry, original in zip(result['views'],parent,strict=True):
        disposition = original['coexistence_status']
        expected = {'view_id':original['view_id'], 'parent_status':disposition,
                    'critical_interval':original['critical_interval'], 'status':disposition, 'proof':None}
        if disposition == record.OPEN:
            w, m = Q(original['w']), Q(original['mean'])
            r = Q(1,2)-abs(m-Q(1,2))
            b = (2*w*r*(1-r)-1)/(r*(1-r))
            record.need(b > 0 and b == Q(original['local_positive_boundary']), 'independent linear value')
            inequality = analytic(r,b)
            if inequality['global_quartic_margin'] > 0:
                method, closed = 'analytic', True
                proof = {'method':method, **inequality}
            else:
                method = 'full_amplitude_polynomial'
                cells = entry['proof']['cells']
                checked = check_cells(cells,r,b,terms,proposals[w,r],protocol)
                leaves.extend(checked)
                closed = all(checked)
                proof = {'method':method, 'cells':cells, **inequality}
            if closed:
                low,high = map(Q,original['critical_interval'])
                record.need(low <= b <= high, 'source enclosure consistency')
                targets[entry['view_id']] = b
                methods[method] += 1
                expected.update(status=record.CLOSED, critical_interval=[b,b])
            expected['proof'] = proof
        match(entry, expected, 'complete critical result')
        counts[expected['status']] += 1

    grid = []
    for state in states:
        if state['view_id'] in targets:
            uniform = not Q(state['b']) < targets[state['view_id']]
            old_global = state['coupled_global_gate']
            if not uniform:
                record.need(not old_global, 'no contradiction with prior uniform certificate')
            grid.append({'case_id': state['case_id'], 'uniform_unique': uniform,
                         'new_uniform_certificate': uniform and not old_global})
    match(result['grid'],grid,'all resolved-view grid roles')
    report = {'views':sum(counts.values()), 'inherited_grid_roles':len(states), 'closed':len(targets),
              'closed_by_method':dict(methods), 'dispositions':dict(counts),
              'polynomial_subintervals':len(leaves), 'polynomial_refusals':leaves.count(False),
              'new_uniform_grid_certificates':sum(s['new_uniform_certificate'] for s in grid),
              'resolved_view_grid_roles':len(grid), 'uniform_grid_roles':sum(s['uniform_unique'] for s in grid)}
    match(result['counts'],report,'audited counts')
    return {'status':'PASS', 'freeze_sha256':pin, 'study_sha256':study_sha, 'counts':report,
            'independent_cosine_interpolation':True, 'optimizer_imported':False, 'physical_validation':False}
