"""IAPWS G7-04 correlation and unretuned PR infinite-dilution Henry limit."""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, localcontext
import importlib.util
from pathlib import Path

R = D('8.31446261815324')
SPECIES = ('H2_g','O2_g','H2O_g')
p = Path(__file__).resolve().parent.parent/'cubic-gas-thermodynamics-v1/eos.py'
spec = importlib.util.spec_from_file_location('henry_frozen_PR_parameters_roots',p)
eos = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eos)


def context():
    return Context(prec=90,rounding=ROUND_HALF_EVEN)


def correlation(T,solute,card):
    with localcontext(context()):
        T = D(T)
        if solute not in card['solutes'] or not T.is_finite():
            raise ValueError('supported solute and finite T required')
        c=card['solutes'][solute]
        if not D(c['fit_Tmin_K'])<=T<=D(c['fit_Tmax_K']):
            raise ValueError('outside published fitted temperature range')
        tr=T/D(card['Tc_K']);tau=1-tr
        if not 0<tau<1:
            raise ValueError('subcritical pure-water boundary required')
        ps=D(card['pc_Pa'])*(sum((D(x['a'])*tau**D(x['b']) for x in card['saturation_coefficients']),D(0))/tr).exp()
        logratio=D(c['A'])/tr+D(c['B'])*tau**D('.355')/tr+D(c['C'])*tr**D('-.41')*tau.exp()
        return {'p_sat_Pa':ps,'ln_kH_over_1GPa':(ps/D('1e9')).ln()+logratio,'kH_Pa':ps*logratio.exp()}


def pr_limit(T,P,card,kij):
    """New bounded pure-water dense branch;previous kernels/domains untouched."""
    with localcontext(context()):
        T,P=D(T),D(P)
        if not T.is_finite() or not P.is_finite() or not 500<=T<=600 or not 10000<=P<=12500000:
            raise ValueError('restricted new Henry-comparison computational domain')
        if len(kij)!=3 or any(len(row)!=3 for row in kij):
            raise ValueError('three-species interactions required')
        k=[[D(v) for v in row] for row in kij]
        if any(not x.is_finite() or abs(x)>D('.2') for row in k for x in row) or any(k[i][i]!=0 or k[i][j]!=k[j][i] for i in range(3) for j in range(3)):
            raise ValueError('finite bounded symmetric interactions with zero diagonal required')
        pure=[eos.parameters(T,card['species'][name]) for name in SPECIES]
        aw,bw=pure[2][0],pure[2][2]
        A,B=aw*P/(R*T)**2,bw*P/(R*T)
        sq=D(2).sqrt();roots=[]
        for Z in eos.roots(A,B):
            v=Z*R*T/P
            pv=-R*T/(v-bw)**2+aw*(2*v+2*bw)/(v*v+2*bw*v-bw*bw)**2
            lr=((Z+(1+sq)*B)/(Z+(1-sq)*B)).ln()
            water=Z-1-(Z-B).ln()-A/(2*sq*B)*lr
            phis=[]
            for i in range(2):
                ai,bi=pure[i][0],pure[i][2]
                cross=(1-k[i][2])*(ai*aw).sqrt()
                phis.append(bi/bw*(Z-1)-(Z-B).ln()-A/(2*sq*B)*(2*cross/aw-bi/bw)*lr)
            roots.append({'Z':Z,'v_m3_mol':v,'mechanically_stable':pv<0,
                          'ln_phi_water':water,'ln_phi_solutes_infinite_dilution':phis})
        stable=[i for i,r in enumerate(roots) if r['mechanically_stable']]
        if not stable:
            raise ArithmeticError('no mechanically stable water root')
        dense,dilute=stable[0],stable[-1]
        return {'roots':roots,'dense_root_index':dense,'dilute_root_index':dilute,
                'ln_kH_over_1GPa':[(P/D('1e9')).ln()+v for v in roots[dense]['ln_phi_solutes_infinite_dilution']],
                'kH_Pa':[P*v.exp() for v in roots[dense]['ln_phi_solutes_infinite_dilution']],
                'water_ln_fugacity_dense_minus_dilute':roots[dense]['ln_phi_water']-roots[dilute]['ln_phi_water']}
