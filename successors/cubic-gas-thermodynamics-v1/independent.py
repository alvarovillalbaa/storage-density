"""Pressure-integral audit: physical-volume EOS, implicit derivatives, Gaussian quadrature.

This file never imports the primary EOS or driver. Report verification is read-only.
"""
from decimal import Decimal as D, Context, localcontext, ROUND_HALF_EVEN
from functools import lru_cache
import math

R = D('8.31446261815324')


@lru_cache(maxsize=2)
def gauss(n):
    """Legendre roots/weights refined in a private decimal context."""
    with localcontext(Context(prec=95, rounding=ROUND_HALF_EVEN)):
        out = []
        for i in range(1, n+1):
            x = D(str(math.cos(math.pi*(i-.25)/(n+.5))))
            for _ in range(30):
                p0, p1 = D(1), x
                for k in range(2, n+1):
                    p0, p1 = p1, ((2*k-1)*x*p1-(k-1)*p0)/k
                dp = n*(x*p1-p0)/(x*x-1)
                step = p1/dp
                x -= step
                if abs(step) < D('1e-90'):
                    break
            w = 2/((1-x*x)*dp*dp)
            out.append(((x+1)/2, w/2))
        return tuple(sorted(out))


def raw(T, p, card):
    """Find vapor volume directly, independently of a compressibility cubic."""
    tc, pc, w = (D(card[k]) for k in ('Tc_K', 'pc_Pa', 'acentric'))
    kappa = D('0.37464')+w*(D('1.54226')-D('0.26992')*w)
    rt = (T/tc).sqrt()
    q = 1+kappa-kappa*rt
    base = D('0.45724')*R**2*tc**2/pc
    a, aT = base*q*q, -base*q*kappa*rt/T
    b = D('0.07780')*R*tc/pc
    def f(v):
        den = v*v+2*b*v-b*b
        pressure = R*T/(v-b)-a/den
        pv = -R*T/(v-b)**2+a*(2*v+2*b)/den**2
        pt = R/(v-b)-aT/den
        return pressure-p, pv, pt
    lo, hi = R*T/(2*p), 2*R*T/p+4*b
    if lo <= b or f(lo)[0] <= 0 or f(hi)[0] >= 0:
        raise ValueError('independent dilute-vapor bracket denied')
    v = R*T/p+b
    for _ in range(180):
        fv, pv, pt = f(v)
        if fv > 0:
            lo = v
        else:
            hi = v
        if abs(fv) < p*D('1e-83'):
            break
        proposed = v-fv/pv
        v = proposed if lo < proposed < hi else (lo+hi)/2
    else:
        raise ValueError('independent volume solve exhausted')
    if pv >= 0:
        raise ValueError('independent unstable branch')
    z = p*v/(R*T)
    vT = -pt/pv
    zT = p/R*(vT/T-v/T**2)
    return z, zT, v, pv


def integrate(temperature, pressure, card, n=32):
    with localcontext(Context(prec=95, rounding=ROUND_HALF_EVEN)):
        T, p = D(temperature), D(pressure)
        I, IT = D(0), D(0)
        for x, weight in gauss(n):
            z, zT, _, _ = raw(T, p*x, card)
            I += weight*(z-1)/x
            IT += weight*zT/x
        z, _, v, pv = raw(T, p, card)
        return {'Z':z, 'v_m3_mol':v, 'ln_phi':I, 'g_res_J_mol':R*T*I,
                'h_res_J_mol':-R*T*T*IT, 's_res_J_mol_K':-R*(I+T*IT),
                'p_v_Pa_mol_m3':pv}


def check(report, ideal_cases, water, card, tolerance):
    """Audit every scheduled reaction and every scalar residual/comparison field."""
    with localcontext(Context(prec=95, rounding=ROUND_HALF_EVEN)):
        checks, errors, maxima = 0, [], {}
        if report['empirical_validation'] is not False or report['control_authority'] != 'none' or report['source_cases_reused'] is not True or report['independent_physical_confirmation'] is not False:
            raise ValueError('report evidence boundary differs')
        def close(path, actual, expected):
            nonlocal checks
            checks += 1
            a, e = D(actual), D(expected)
            gap = abs(a-e)
            maxima[path.split('/')[-1]] = max(maxima.get(path.split('/')[-1], D(0)), gap)
            if not a.is_finite() or gap > D(tolerance['absolute'])+D(tolerance['relative'])*max(abs(a), abs(e)):
                errors.append(path)
        if report['case_count'] != 18 or len(report['cases']) != 18 or len(ideal_cases) != 18:
            raise ValueError('scheduled count differs')
        if len({r['case_id'] for r in report['cases']}) != 18:
            raise ValueError('duplicate case')
        cache, refinement = {}, D(0)
        for row, old in zip(report['cases'], ideal_cases, strict=True):
            if row['case_id'] != old['case_id'] or row['temperature_K'] != old['conditions']['temperature_K']:
                raise ValueError('case identity differs')
            T = D(row['temperature_K'])
            if set(row['reaction']) != {'delta_g_J','delta_h_J','delta_s_J_K','reversible_work_J','heat_rejected_J','reversible_voltage_V','work_shift_from_ideal_J'}:
                raise ValueError('reaction output fields differ')
            if row['evidence_class'] != 'PR_model_form_sensitivity_added_to_NIST_ideal_reference' or row['empirical_validation'] is not False or row['control_authority'] != 'none':
                raise ValueError('scope metadata differs')
            if len(row['species']) != 3:
                raise ValueError('species count differs')
            dg = dh = ds = D(0)
            for item, src, species, nu in zip(row['species'], old['species_ledger'], ('H2_g','O2_g','H2O_g'), (D(-1),D('-.5'),D(1)), strict=True):
                p = old['conditions']['species_pressures_Pa'][species]
                if item['species'] != species or item['pressure_Pa'] != p or D(item['stoichiometry']) != nu:
                    raise ValueError('species identity differs')
                if item['residual']['phase_rule'] != 'largest physical root; negative p_v; minimum Gibbs among stable roots':
                    raise ValueError('phase metadata differs')
                key = row['temperature_K'], p, species
                if key not in cache:
                    val = integrate(key[0], p, card['species'][species])
                    low = integrate(key[0], p, card['species'][species], 16)
                    for k in val:
                        gap = abs(val[k]-low[k])
                        refinement = max(refinement, gap/max(1,abs(val[k])))
                        if gap > D(tolerance['absolute'])+D(tolerance['relative'])*max(abs(val[k]),abs(low[k])):
                            errors.append('/refinement/'+str(key)+'/'+k)
                    cache[key] = val
                val = cache[key]
                for k, e in val.items():
                    close(row['case_id']+'/'+species+'/'+k, item['residual'][k], e)
                h = D(src['h_J_mol'])+val['h_res_J_mol']
                s = D(src['s_actual_J_mol_K'])+val['s_res_J_mol_K']
                mu = D(src['chemical_potential_J_mol'])+val['g_res_J_mol']
                for k,e in [('h_J_mol',h),('s_J_mol_K',s),('mu_J_mol',mu)]:
                    close(row['case_id']+'/'+species+'/'+k,item[k],e)
                dg += nu*mu
                dh += nu*h
                ds += nu*s
                close(row['case_id']+'/'+species+'/Gibbs_identity', h-T*s, mu)
                # Deflate the physical-volume polynomial to discover remaining roots.
                tc, pc, w = (D(card['species'][species][k]) for k in ('Tc_K','pc_Pa','acentric'))
                b = D('.07780')*R*tc/pc
                kap = D('.37464')+D('1.54226')*w-D('.26992')*w*w
                a = D('.45724')*R*R*tc*tc/pc*(1+kap*(1-(T/tc).sqrt()))**2
                v = val['v_m3_mol']
                c2 = b-R*T/D(p)
                c1 = a/D(p)-2*b*R*T/D(p)-3*b*b
                q1, q0 = c2+v, c1+v*(c2+v)
                disc = q1*q1-4*q0
                other = [] if disc < 0 else [(-q1-disc.sqrt())/2,(-q1+disc.sqrt())/2]
                physical = sorted(x for x in [v,*other] if x > b)
                roots = item['residual']['roots']
                if len(roots) != len(physical):
                    errors.append(row['case_id']+'/'+species+'/root_count')
                for j,(root, vol) in enumerate(zip(roots, physical)):
                    z = D(p)*vol/(R*T)
                    den = vol*vol+2*b*vol-b*b
                    pv = -R*T/(vol-b)**2+a*(2*vol+2*b)/den**2
                    sq = D(2).sqrt()
                    # Helmholtz integral from infinite volume, plus pV/RT and ln Z.
                    arRT = -(1-b/vol).ln()-a/(2*sq*b*R*T)*((vol+(1+sq)*b)/(vol+(1-sq)*b)).ln()
                    lp = arRT+z-1-z.ln()
                    for k,e in [('Z',z),('p_v_Pa_mol_m3',pv),('ln_phi',lp)]:
                        close(row['case_id']+'/'+species+'/root'+str(j)+'/'+k,root[k],e)
                    if root['mechanically_stable'] is not (pv < 0):
                        errors.append(row['case_id']+'/'+species+'/root_stability')
                    if pv < 0 and val['ln_phi'] > lp+D('1e-40'):
                        errors.append(row['case_id']+'/'+species+'/phase_minimum')
            expected = {'delta_g_J':dg,'delta_h_J':dh,'delta_s_J_K':ds,'reversible_work_J':-dg,
                        'heat_rejected_J':-T*ds,'reversible_voltage_V':-dg/(2*D('96485.3321233100184')),
                        'work_shift_from_ideal_J':-dg-D(old['reaction']['reversible_electrical_work_J_mol'])}
            for k,e in expected.items():
                close(row['case_id']+'/'+k,row['reaction'][k],e)
            close(row['case_id']+'/first_law',-dh,-dg-T*ds)
        if len(report['water_comparison']) != 9:
            raise ValueError('water comparison count differs')
        for item, source in zip(report['water_comparison'],water['cases'],strict=True):
            T, p = source['input']['temperature_K'], str(int(D(source['input']['pressure_MPa'])*1000000))
            if item['case_id'] != source['case_id']:
                raise ValueError('water identity differs')
            pr = cache[(T,p,'H2O_g')]
            wr = source['output']['residual']; rt = D('.461526')*D(T)
            expected = {'PR_Z':pr['Z'], 'IF97_Z':D(source['output']['total']['z']),
                        'PR_g_RT':pr['ln_phi'],'IF97_g_RT':D(wr['g_kJ_kg'])/rt,
                        'PR_h_RT':pr['h_res_J_mol']/(R*D(T)),'IF97_h_RT':D(wr['h_kJ_kg'])/rt,
                        'PR_s_R':pr['s_res_J_mol_K']/R,'IF97_s_R':D(wr['s_kJ_kg_K'])/D('.461526')}
            for k,e in expected.items():
                close(item['case_id']+'/'+k,item[k],e)
            for k in ('Z','g_RT','h_RT','s_R'):
                close(item['case_id']+'/difference_'+k,item['PR_minus_IF97_'+k],expected['PR_'+k]-expected['IF97_'+k])
        return {'status':'PASS' if not errors else 'RETAINED_DENIALS','checks':checks,'errors':errors,
                'unique_species_states':len(cache),'reaction_cases':18,'water_states':9,
                'maximum_normalized_16_to_32_refinement':str(refinement),
                'maximum_absolute_gaps_by_field':{k:str(v) for k,v in sorted(maxima.items())},
                'method':'physical-volume roots + pressure integrals and implicit T derivative; Helmholtz phase audit',
                'independence':'separate arithmetic implementation; shared EOS, source constants and NIST/IF97 inputs',
                'empirical_validation':False,'control_authority':'none'}
