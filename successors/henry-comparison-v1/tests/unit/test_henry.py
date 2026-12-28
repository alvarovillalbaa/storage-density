"""Pseudo-coefficient and pseudo-fluid development; no registered comparisons."""
from copy import deepcopy
from decimal import Decimal as D, localcontext, getcontext, setcontext, Inexact
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import henry
import reference
import study

SAME={'species':{name:{'Tc_K':'800','pc_Pa':'5000000','acentric':'0.1'} for name in henry.SPECIES}}
DIFFERENT={'species':{name:{'Tc_K':tc,'pc_Pa':'5000000','acentric':'0.1'} for name,tc in zip(henry.SPECIES,['100','200','800'])}}
ZERO=[['0']*3 for _ in range(3)]
CORR={'Tc_K':'800','pc_Pa':'5000000','saturation_coefficients':[{'a':'0','b':b} for b in ['1','1.5','3','3.5','4','7.5']],
      'solutes':{'H2_g':{'A':'0','B':'0','C':'0','fit_Tmin_K':'500','fit_Tmax_K':'600'}}}


class HenryTests(unittest.TestCase):
    def test_zero_correlation_equals_pressure(self):
        a=henry.correlation('560','H2_g',CORR)
        b=reference.correlation('560','H2_g',CORR)
        self.assertEqual(a['p_sat_Pa'],D(5000000))
        self.assertEqual(a['kH_Pa'],D(5000000))
        with localcontext(reference.context()):
            self.assertLess(abs(a['ln_kH_over_1GPa']-b['ln_kH_over_1GPa']),D('1e-80'))

    def test_distinct_correlation_arithmetic(self):
        c=deepcopy(CORR);c['saturation_coefficients'][0]['a']='-1.2';c['saturation_coefficients'][1]['a']='0.3'
        c['solutes']['H2_g'].update(A='-2',B='1.5',C='0.7')
        a=henry.correlation('560','H2_g',c);b=reference.correlation('560','H2_g',c)
        with localcontext(reference.context()):
            for k in a:self.assertLess(abs(a[k]-b[k])/max(D(1),abs(b[k])),D('1e-75'))

    def test_identical_fluids_trace_phi_equals_solvent(self):
        point=henry.pr_limit('560','850000',SAME,ZERO)
        root=point['roots'][point['dense_root_index']]
        with localcontext(henry.context()):
            for value in root['ln_phi_solutes_infinite_dilution']:
                self.assertLess(abs(value-root['ln_phi_water']),D('1e-80'))

    def test_closed_limit_matches_extensive_derivative(self):
        a=henry.pr_limit('560','850000',DIFFERENT,ZERO)
        b=reference.limit('560','850000',DIFFERENT,ZERO)
        self.assertEqual(len(a['roots']),len(b['point']['roots']))
        with localcontext(reference.context()):
            for x,y in zip(a['ln_kH_over_1GPa'],b['ln_kH_over_1GPa']):self.assertLess(abs(x-y),D('1e-60'))

    def test_inactive_interaction_pairs(self):
        base=henry.pr_limit('560','850000',DIFFERENT,ZERO)
        for pair,unaffected in [((0,1),[0,1]),((0,2),[1]),((1,2),[0])]:
            k=deepcopy(ZERO);i,j=pair;k[i][j]=k[j][i]='0.05'
            out=henry.pr_limit('560','850000',DIFFERENT,k)
            for index in unaffected:self.assertEqual(out['ln_kH_over_1GPa'][index],base['ln_kH_over_1GPa'][index])
            self.assertEqual([r['Z'] for r in out['roots']],[r['Z'] for r in base['roots']])

    def test_fit_domain_and_kernel_domain_refused(self):
        for T in ['499','601','NaN']:
            with self.assertRaises(ValueError):henry.correlation(T,'H2_g',CORR)
        for T,P in [('499','850000'),('601','850000'),('560','13000000')]:
            with self.assertRaises(ValueError):henry.pr_limit(T,P,DIFFERENT,ZERO)

    def test_private_context(self):
        expected=henry.pr_limit('560','850000',DIFFERENT,ZERO)
        old=getcontext().copy()
        try:
            getcontext().prec=7;getcontext().traps[Inexact]=True
            self.assertEqual(henry.pr_limit('560','850000',DIFFERENT,ZERO),expected)
            self.assertEqual(getcontext().prec,7)
        finally:setcontext(old)

    def test_strict_evidence_JSON(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)

    def test_source_card_and_protocol_counts(self):
        card,p,_=study.sources()
        self.assertEqual(len(card['benchmarks']),8)
        self.assertEqual(len(p['temperatures_K'])*len(study.interactions())*len(p['solutes']),42)
        self.assertEqual(42*len(p['finite_dilution_epsilons']),126)
        self.assertEqual(len(study.interactions()),7)


if __name__=='__main__':unittest.main()
