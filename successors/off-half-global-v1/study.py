"""Build exact analytic and full-amplitude certificates."""
from collections import Counter
from fractions import Fraction as Q
from math import comb

import record


def local_boundary(w, m):
    return 2*w-1/(m*(1-m))


def analytic(m, b):
    spread = Q(2,5)*(m-Q(1,2))**2
    q4 = (Q(1,2)+6*spread)/(Q(1,4)-spread)**3/24
    third = 1/(1-m)**2-1/m**2
    return {'entropy_quartic_lower': q4, 'cubic_derivative': third,
            'global_quartic_margin': q4-third**2/(48*b)}


def add(left, right, weight=1, shift=0):
    left.extend([Q(0)]*max(0, len(right)+shift-len(left)))
    for i, v in enumerate(right, shift):
        left[i] += weight*v


def product(left, right):
    result = [Q(0)]*(len(left)+len(right)-1)
    for i, v in enumerate(left):
        add(result, right, v, i)
    return result


def entropy(m, terms):
    x = m-Q(1,2)
    powers = [Q(0)]*(2*terms+1)
    for j in range(1, terms+1):
        k = 2*j
        weight = Q(2**k, k*(k-1))
        for i in range(2,k+1):
            powers[i] += weight*comb(k,i)*x**(k-i)
    third = 1/(1-m)**2-1/m**2
    curvature_cost = 2*powers[2]-4+abs(third-6*powers[3])
    powers[2:4] = [Q(0), third/6]
    return powers, curvature_cost


def lower_polynomial(m, b, terms, pair):
    """Expand the scaled lower energy in amplitude using Laurent harmonics."""
    r, s = pair
    p, cost = entropy(m, terms)
    weights = {n: b*(n*n-1) for n in range(2,3*(len(p)-2)+1)}
    record.need(weights[2] > cost, 'strict higher-mode curvature')
    g = [(weights[2]*r*r+weights[3]*s*s)/4]
    residual = {n: [] for n in weights}
    residual[2], residual[3] = [weights[2]*r], [weights[3]*s]
    stencil = {1: ([Q(1,2)],0), 2: ([r/2],1), 3: ([s/2],1)}
    power = {0: [Q(1)]}
    for k in range(1,len(p)):
        out = {}
        for i, row in power.items():
            for n, (coefficient, shift) in stencil.items():
                for signed in (n,-n):
                    add(out.setdefault(i+signed, []), row, coefficient[0], shift)
        power = out
        if 2 <= k < len(p)-1:
            for n in weights.keys() & power.keys():
                add(residual[n], power[n], 2*(k+1)*p[k+1], k-2)
        if k == 3:
            record.need(not power[0][0], 'scaled cubic mean')
            add(g, power[0][1:], p[k])
        if k >= 4:
            add(g, power[0], p[k], k-4)
    for n, coeffs in residual.items():
        if coeffs:
            add(g, product(coeffs, coeffs), -1/(4*(weights[n]-cost)))
    return g, cost


def bernstein_lower(poly, lo, hi, degree):
    record.need(len(poly) <= degree+1, 'bounded polynomial degree')
    scaled = [Q(0)]
    for coefficient in reversed(poly):
        scaled = product(scaled, [lo,hi-lo])
        scaled[0] += coefficient
    scaled = scaled[:degree+1]
    return min(sum(c*Q(comb(i,k),comb(degree,k)) for k,c in enumerate(scaled[:i+1]))
               for i in range(degree+1))


def cover(poly, lo, hi, protocol):
    floor = Q(protocol['positivity_floor'])
    stack, leaves = [(lo,hi,0)], []
    while stack:
        a,b,depth = stack.pop()
        bound = bernstein_lower(poly, a, b, protocol['bernstein_degree'])
        if bound >= floor or depth == protocol['max_interval_splits']:
            leaves.append({'a': [a,b], 'lower_times_million': (bound*10**6)//1, 'positive': bound >= floor})
        else:
            mid = (a+b)/2
            stack.extend([(mid,b,depth+1),(a,mid,depth+1)])
    return leaves


def finite(m, b, terms, candidates, protocol):
    cells = []
    for i, pair in enumerate(candidates):
        lo, hi = [2*m*j/len(candidates) for j in (i,i+1)]
        record.need(hi+hi**2*sum(map(abs,pair)) <= 1, 'bounded trial field')
        poly, cost = lower_polynomial(m, b, terms, pair)
        cells.append({'a': [lo,hi], 'proposal': list(pair), 'curvature_cost': cost,
                      'subintervals': cover(poly, lo, hi, protocol)})
    return cells


def execute(pin, protocol):
    views, states = record.sources(protocol)
    terms, proposals = record.candidates()
    rows, by_view = [], {}
    for source in views:
        view_id = source['view_id']
        disposition = source['coexistence_status']
        row = {'view_id': view_id, 'parent_status': disposition, 'critical_interval': source['critical_interval'],
               'status': disposition, 'proof': None}
        if disposition == record.OPEN:
            w, mean = Q(source['w']), Q(source['mean'])
            r = min(mean,1-mean)
            b = local_boundary(w, r)
            record.need(b > 0 and b == Q(source['local_positive_boundary']), 'positive linear boundary')
            proof = analytic(r,b)
            if proof['global_quartic_margin'] > 0:
                row['proof'] = {'method': 'analytic', **proof}
                closed = True
            else:
                cells = finite(r, b, terms, proposals[w,r], protocol)
                closed = all(leaf['positive'] for cell in cells for leaf in cell['subintervals'])
                row['proof'] = {'method': 'full_amplitude_polynomial', **proof, 'cells': cells}
            if closed:
                need_lo, need_hi = map(Q,source['critical_interval'])
                record.need(need_lo <= b <= need_hi, 'consistency with inherited enclosure')
                row.update(status=record.CLOSED, critical_interval=[b,b])
                by_view[view_id] = b
        rows.append(row)
    grid = []
    for s in states:
        if s['view_id'] in by_view:
            b = Q(s['b'])
            uniform = b >= by_view[s['view_id']]
            grid.append({'case_id': s['case_id'], 'uniform_unique': uniform,
                         'new_uniform_certificate': uniform and not s['coupled_global_gate']})
    methods = Counter(r['proof']['method'] for r in rows if r['status'] == record.CLOSED)
    leaves = [leaf for r in rows if r['proof'] for cell in r['proof'].get('cells',()) for leaf in cell['subintervals']]
    counts = {'views': len(rows), 'inherited_grid_roles': len(states), 'closed': len(by_view),
              'closed_by_method': dict(methods), 'dispositions': dict(Counter(r['status'] for r in rows)),
              'polynomial_subintervals': len(leaves), 'polynomial_refusals': sum(not l['positive'] for l in leaves),
              'new_uniform_grid_certificates': sum(s['new_uniform_certificate'] for s in grid),
              'resolved_view_grid_roles': len(grid), 'uniform_grid_roles': sum(s['uniform_unique'] for s in grid)}
    return {**record.header(pin,protocol), 'views': rows, 'grid': grid, 'counts': counts,
            'inherited_grid_sha256': record.digest(states), 'inherited_views_sha256': record.digest(views)}
