"""Distinct correlation arithmetic and frozen extensive-Helmholtz derivatives."""
from decimal import Context, Decimal as D, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'phase-witness-v1/reference.py'
spec=importlib.util.spec_from_file_location('henry_frozen_volume_Helmholtz',p)
phase=importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase)


def context():
    return Context(prec=110,rounding=ROUND_HALF_EVEN)


def correlation(T,solute,card):
    with localcontext(context()):
        T=D(T);tr=T/D(card['Tc_K']);tau=1-tr;s=tau.sqrt()
        coefficients={int(D(row['b'])*2):D(row['a']) for row in card['saturation_coefficients']}
        value=D(0)
        for power in reversed(range(16)):
            value=value*s+coefficients.get(power,D(0))
        lnps=D(card['pc_Pa']).ln()+value/tr
        c=card['solutes'][solute]
        ratio=D(c['A'])/tr+D(c['B'])*(D('.355')*tau.ln()).exp()/tr+D(c['C'])*(-D('.41')*tr.ln()+tau).exp()
        log=lnps+ratio-D('1e9').ln()
        return {'p_sat_Pa':lnps.exp(),'ln_kH_over_1GPa':log,'kH_Pa':(lnps+ratio).exp()}


def limit(T,P,card,kij):
    with localcontext(context()):
        point=phase.state(T,P,['0','0','1'],card,kij)
        stable=[i for i,r in enumerate(point['roots']) if r['mechanically_stable']]
        dense=stable[0]
        logs=[(D(P)/D('1e9')).ln()+v for v in point['roots'][dense]['ln_phi'][:2]]
        return {'point':point,'dense_root_index':dense,'ln_kH_over_1GPa':logs,
                'kH_Pa':[(v+D('1e9').ln()).exp() for v in logs]}


def finite_dilution(T,P,index,epsilon,card,kij):
    with localcontext(context()):
        e=F(epsilon);q=[F(0),F(0),1-e];q[index]=e
        point=phase.state(T,P,list(map(str,q)),card,kij)
        root=next(r for r in point['roots'] if r['mechanically_stable'])
        return (D(P)/D('1e9')).ln()+root['ln_phi'][index]
