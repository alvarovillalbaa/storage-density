"""Original pure-fluid PR departures; no fitted/device or mixture claims."""
from decimal import Context, Decimal as D, localcontext, ROUND_HALF_EVEN
import re

R = D('8.31446261815324')
F = D('96485.3321233100184')
SPECIES = ('H2_g', 'O2_g', 'H2O_g')
NUMBER = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z', re.ASCII)


def context():
    return Context(prec=70, rounding=ROUND_HALF_EVEN)


def number(s):
    if type(s) is not str or len(s) > 100 or not NUMBER.fullmatch(s):
        raise ValueError('bounded plain decimal string required')
    return D(s)


def text(v):
    if not v.is_finite():
        raise ValueError('nonfinite output')
    return '0' if v == 0 else format(v, '.60E')


def parameters(T, card):
    tc, pc, w = (number(card[k]) for k in ('Tc_K', 'pc_Pa', 'acentric'))
    if tc <= 0 or pc <= 0 or not -1 < w < 1:
        raise ValueError('parameter domain')
    k = D('.37464') + D('1.54226')*w - D('.26992')*w*w
    q = (T/tc).sqrt()
    f = 1 + k*(1-q)
    ac = D('.45724')*R*R*tc*tc/pc
    a = ac*f*f
    da = -ac*f*k/(tc*q)
    b = D('.07780')*R*tc/pc
    return a, da, b


def roots(A, B):
    """Isolate the real cubic roots at its derivative extrema, then bisect."""
    c2, c1, c0 = B-1, A-2*B-3*B*B, -A*B+B*B+B**3
    def poly(z):
        return ((z+c2)*z+c1)*z+c0
    lo, hi = B, 2+abs(c2)+abs(c1)+abs(c0)
    cuts = [lo, hi]
    discriminant = c2*c2-3*c1
    if discriminant > 0:
        d = discriminant.sqrt()
        cuts.extend(x for x in ((-c2-d)/3, (-c2+d)/3) if lo < x < hi)
    cuts.sort()
    answer = []
    for l, h in zip(cuts, cuts[1:]):
        fl, fh = poly(l), poly(h)
        if fl == 0 and l > B:
            answer.append(l)
        if fl*fh < 0:
            for _ in range(250):
                m = (l+h)/2
                fm = poly(m)
                if fm == 0:
                    l = h = m
                    break
                if fl*fm > 0:
                    l, fl = m, fm
                else:
                    h = m
            answer.append((l+h)/2)
    if poly(hi) == 0:
        answer.append(hi)
    return sorted(set(answer))


def _state(T, p, card):
    a, da, b = parameters(T, card)
    A, B = a*p/(R*T)**2, b*p/(R*T)
    sq = D(2).sqrt()
    def properties(z):
        v = z*R*T/p
        pv = -R*T/(v-b)**2+a*(2*v+2*b)/(v*v+2*b*v-b*b)**2
        logratio = ((z+(1+sq)*B)/(z+(1-sq)*B)).ln()
        lnphi = z-1-(z-B).ln()-A/(2*sq*B)*logratio
        return v, pv, logratio, lnphi
    candidates = roots(A, B)
    if not candidates:
        raise ValueError('no physical PR root')
    records = []
    for z in candidates:
        v, pv, lr, lp = properties(z)
        records.append({'Z':text(z), 'p_v_Pa_mol_m3':text(pv), 'ln_phi':text(lp),
                        'mechanically_stable':pv < 0})
    z = candidates[-1]
    v, pv, lr, lp = properties(z)
    stable = [D(x['ln_phi']) for x in records if x['mechanically_stable']]
    if z <= D('.5') or pv >= 0 or not stable or lp-min(stable) > D('1e-55'):
        raise ValueError('largest root is not an admitted stable dilute vapor')
    g = R*T*lp
    h = R*T*(z-1)+(T*da-a)/(2*sq*b)*lr
    s = (h-g)/T
    return {'Z':text(z), 'v_m3_mol':text(v), 'ln_phi':text(lp),
            'g_res_J_mol':text(g), 'h_res_J_mol':text(h), 's_res_J_mol_K':text(s),
            'p_v_Pa_mol_m3':text(pv), 'roots':records,
            'phase_rule':'largest physical root; negative p_v; minimum Gibbs among stable roots'}


def state(temperature_K, pressure_Pa, card):
    with localcontext(context()):
        T, p = number(temperature_K), number(pressure_Pa)
        if not 450 <= T <= 1100 or not 0 < p <= 1200000:
            raise ValueError('restricted computational domain')
        return _state(T, p, card)


def reaction(ideal, card):
    with localcontext(context()):
        T = number(ideal['conditions']['temperature_K'])
        if ideal['constants']['R_J_mol_K'] != str(R) or ideal['constants']['F_C_mol'] != str(F):
            raise ValueError('chemical reference constants differ')
        rows, dg, dh, ds = [], D(0), D(0), D(0)
        if [r['species_id'] for r in ideal['species_ledger']] != list(SPECIES):
            raise ValueError('species order differs')
        for old, nu in zip(ideal['species_ledger'], (D(-1), D('-.5'), D(1))):
            name = old['species_id']
            if D(old['stoichiometric_coefficient']) != nu:
                raise ValueError('stoichiometry differs')
            p = ideal['conditions']['species_pressures_Pa'][name]
            res = state(str(T), p, card['species'][name])
            h = D(old['h_J_mol'])+D(res['h_res_J_mol'])
            s = D(old['s_actual_J_mol_K'])+D(res['s_res_J_mol_K'])
            mu = D(old['chemical_potential_J_mol'])+D(res['g_res_J_mol'])
            if abs(h-T*s-mu) > D('1e-50'):
                raise ValueError('chemical reference fails Gibbs identity')
            rows.append({'species':name, 'pressure_Pa':p, 'stoichiometry':str(nu),
                         'residual':res, 'h_J_mol':text(h), 's_J_mol_K':text(s), 'mu_J_mol':text(mu)})
            dg += nu*mu
            dh += nu*h
            ds += nu*s
        return {'case_id':ideal['case_id'], 'temperature_K':str(T), 'species':rows,
                'reaction':{'delta_g_J':text(dg), 'delta_h_J':text(dh), 'delta_s_J_K':text(ds),
                            'reversible_work_J':text(-dg), 'heat_rejected_J':text(-T*ds),
                            'reversible_voltage_V':text(-dg/(2*F)),
                            'work_shift_from_ideal_J':text(-dg-D(ideal['reaction']['reversible_electrical_work_J_mol']))},
                'evidence_class':'PR_model_form_sensitivity_added_to_NIST_ideal_reference',
                'empirical_validation':False, 'control_authority':'none'}
