"""Nonreacting two-phase PR stationarity via fugacities and Rachford--Rice."""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

R = D('8.31446261815324')
SPECIES = ('H2_g', 'O2_g', 'H2O_g')


def context():
    return Context(prec=90, rounding=ROUND_HALF_EVEN)


def load_parent(relative, name):
    path = Path(__file__).resolve().parent.parent / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


phase = load_parent('phase-witness-v1/phase.py', 'flash_frozen_phase')


def dec(q):
    q = F(q)
    return D(q.numerator) / D(q.denominator)


def normalized(values):
    q = list(map(F, values))
    if len(q) != 3 or min(q) <= 0:
        raise ValueError('strictly positive three-component amounts required')
    return [v / sum(q) for v in q]


def branch(T, P, q, card, kij, dense):
    point = phase.state(T, P, [str(v) for v in normalized(q)], card, kij)
    stable = [i for i, root in enumerate(point['roots']) if root['mechanically_stable']]
    index = stable[0] if dense else stable[-1]
    return point, index, point['roots'][index]


def linear(matrix, rhs):
    a = [list(row) + [v] for row, v in zip(matrix, rhs)]
    for col in range(len(a)):
        pivot = max(range(col, len(a)), key=lambda i: abs(a[i][col]))
        a[col], a[pivot] = a[pivot], a[col]
        if abs(a[col][col]) < D('1e-65'):
            raise ArithmeticError('singular Newton system')
        v = a[col][col]
        a[col] = [x / v for x in a[col]]
        for i in range(len(a)):
            if i != col:
                v = a[i][col]
                a[i] = [x - v * y for x, y in zip(a[i], a[col])]
    return [row[-1] for row in a]


def rachford(z, K):
    if min(K) <= 0 or any(not v.is_finite() for v in K):
        raise ValueError('finite positive K required')
    def f(beta):
        return sum((a * (k - 1) / (1 + beta * (k - 1)) for a, k in zip(z, K)), D(0))
    if not f(D(0)) > 0 > f(D(1)):
        raise ValueError('no strictly interior Rachford--Rice bracket;not a stability result')
    lo, hi = D(0), D(1)
    for _ in range(240):
        beta = (lo + hi) / 2
        if f(beta) > 0:
            lo = beta
        else:
            hi = beta
        if hi - lo < D('1e-60'):
            break
    else:
        raise ArithmeticError('Rachford--Rice budget exhausted')
    beta = (lo + hi) / 2
    x = [a / (1 + beta * (k - 1)) for a, k in zip(z, K)]
    y = [k * a for k, a in zip(K, x)]
    return beta, x, y


def wilson(T, P, card):
    return [D(s['pc_Pa']) / P * (D('5.37') * (1 + D(s['acentric'])) * (1 - D(s['Tc_K']) / T)).exp()
            for s in (card['species'][name] for name in SPECIES)]


def interior_seed(z, K):
    """Expand seed contrast only; final K must still satisfy PR fugacity equality."""
    K = list(K)
    if any(not k.is_finite() for k in K) or min(K) <= 0 or not any(k < 1 for k in K) or not any(k > 1 for k in K):
        raise ValueError('initial K needs finite positive ratios on both sides of1')
    for expansions in range(41):
        f0 = sum((a*(k-1) for a,k in zip(z,K)), D(0))
        f1 = sum((a*(1-1/k) for a,k in zip(z,K)), D(0))
        if f0 > 0 > f1:
            return K, expansions
        if expansions == 40:
            break
        K = [k*2 if f0<=0 and k>1 else k/2 if f1>=0 and k<1 else k for k in K]
    raise ArithmeticError('initial K contrast expansion exhausted;not a stability result')


def solve(T, P, composition, card, kij):
    with localcontext(context()):
        T, P = D(T), D(P)
        exact = phase.composition(composition)
        if min(exact) <= 0:
            raise ValueError('strictly positive bulk required')
        z = [dec(v) for v in exact]
        initial, expansions = interior_seed(z, wilson(T, P, card))
        logK = [v.ln() for v in initial]
        def evaluate(u):
            beta, x, y = rachford(z, [v.exp() for v in u])
            _, _, L = branch(T, P, x, card, kij, True)
            _, _, V = branch(T, P, y, card, kij, False)
            return [v - a + b for v, a, b in zip(u, L['ln_phi'], V['ln_phi'])], beta, x, y
        for iteration in range(80):
            residual, beta, x, y = evaluate(logK)
            norm = max(map(abs, residual))
            if norm < D('1e-40'):
                break
            step = D('1e-18')
            columns = []
            for i in range(3):
                up, down = list(logK), list(logK)
                up[i] += step
                down[i] -= step
                a, b = evaluate(up)[0], evaluate(down)[0]
                columns.append([(v - w) / (2 * step) for v, w in zip(a, b)])
            delta = linear(list(map(list, zip(*columns))), [-v for v in residual])
            for backtrack in range(60):
                alpha = D(2) ** (-backtrack)
                trial = [v + alpha * d for v, d in zip(logK, delta)]
                try:
                    new = evaluate(trial)[0]
                    if max(map(abs, new)) < norm:
                        logK = trial
                        break
                except (ValueError, ArithmeticError):
                    pass
            else:
                raise ArithmeticError('fugacity Newton line search failed')
        else:
            raise ArithmeticError('fugacity Newton budget exhausted')
        liquid = [(1 - F(beta)) * q for q in normalized(x)]
        vapor = [a - b for a, b in zip(exact, liquid)]
        result = amounts(T, P, exact, liquid, card, kij)
        result.update(iterations=iteration + 1, seed_contrast_expansions=expansions,
                      initialization='Wilson K with bounded interior-bracket contrast expansion;not source phase results')
        if min(vapor) <= 0 or max(map(abs, result['mu_L_minus_V_over_RT'])) > D('1e-35'):
            raise ArithmeticError('exact material readback loses stationarity')
        return result


def amounts(T, P, z, liquid, card, kij):
    z = phase.composition(z)
    liquid = list(map(F, liquid))
    vapor = [a - b for a, b in zip(z, liquid)]
    if min(liquid + vapor) <= 0:
        raise ValueError('both phases require positive component amounts')
    lp, li, L = branch(T, P, liquid, card, kij, True)
    vp, vi, V = branch(T, P, vapor, card, kij, False)
    x, y = normalized(liquid), normalized(vapor)
    delta = [dec(a).ln() + b - dec(c).ln() - d for a, b, c, d in zip(x, L['ln_phi'], y, V['ln_phi'])]
    total = dec(sum(liquid)) * L['mixing_G_over_RT'] + dec(sum(vapor)) * V['mixing_G_over_RT']
    return {'liquid_amounts_exact': list(map(str, liquid)), 'vapor_amounts_exact': list(map(str, vapor)),
            'liquid_molar_fraction_exact': str(sum(liquid)), 'vapor_molar_fraction_exact': str(sum(vapor)),
            'liquid': lp, 'vapor': vp, 'liquid_root_index': li, 'vapor_root_index': vi,
            'mu_L_minus_V_over_RT': delta, 'G_mix_over_RT_per_mol_feed': total}
