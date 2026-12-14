from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record
import study


class ActivePulseTests(unittest.TestCase):
    def setUp(self):
        self.p = record.load(record.HERE/'protocol.json')
        self.points = [(0,Q(0),Q(39,10)),(1,Q(3),Q(38,10)),(2,Q(8),Q(37,10))]
        self.keyed = {k:(t,v) for k,t,v in self.points}

    def test_exact_root_clock_can_move_off_first_sample(self):
        fixed = kernel.certificate(self.points,Q(0),54,True)
        self.assertGreater(fixed['error_interval_V'][0],0)
        found = kernel.unknown_onset(self.points,Q(1),fixed,self.p)
        self.assertEqual(found['error_interval_V'],[0,0])
        audit.verify_onset(found,Q(1),self.keyed,self.p)

    def test_signed_sag_full_cover_and_tamper(self):
        rows = [(0,Q(0),Q(4)),(1,Q(1),Q(3)),(2,Q(2),Q(2)),(3,Q(3),Q(9,4))]
        fixed = kernel.certificate(rows,Q(0),54,True)
        fit = kernel.unknown_onset(rows,Q(2),fixed,self.p)
        points = {i:(t,v) for i,t,v in rows}
        self.assertTrue(fit['error_interval_V'][0]>0)
        audit.verify_onset(fit,Q(2),points,self.p)
        later = fit['cover'][0]
        changed = {**fit,'cover':[[Q(1,10000),*later[1:]],*fit['cover'][1:]]}
        with self.assertRaisesRegex(ValueError,'whole-onset cover'):
            audit.verify_onset(changed,Q(2),points,self.p)

    def test_literal_linear_optimum(self):
        fit = kernel.certificate(self.points,Q(0),54,False)
        a,b = audit.verify_fixed(fit,self.keyed,False)
        self.assertEqual(a,b)
        self.assertGreater(a,0)

    def test_window_coverage_and_original_pulse_origin(self):
        rows = [(i,Q(20+t),Q(-1),v) for i,t,v in self.points]
        late = study.window(rows,Q(1),'full',['3','8'],self.p)
        self.assertEqual(late,{'window':'full','status':'WINDOW_NOT_COVERED','available_samples':2})
        result = study.window(rows,None,'full',['0',None],self.p)
        self.assertEqual(result['sqrt_onset_bracket']['status'],'NO_PRECEDING_NONACTIVE_SAMPLE')

    def test_interior_root_fit(self):
        rows = [(0,Q(0),Q(79,20)),(1,Q(2),Q(77,20)),(2,Q(6),Q(75,20))]
        first = kernel.certificate(rows,Q(0),54,True)
        fit = kernel.unknown_onset(rows,Q(1),first,self.p)
        self.assertLessEqual(fit['error_interval_V'][1],Q(1,10**8))
        self.assertNotIn(Q(fit['attaining_upper']['delta_s']),(Q(0),Q(1)))

    def test_readers_agree_on_binary64(self):
        for token in ['0x0.0p+0','-0x0.0p+0','-0x1.0000000000000p+0','0x1.2666666666666p+1']:
            self.assertEqual(record.floating(token),record.lexical(token))

    def test_nested_error_screens(self):
        bracket = (Q(1,1000),Q(10001,10000000))
        for limit,status in [(Q(1,2000),'EXCLUDED'),(Q(1,1000),'UNRESOLVED_AT_BOUND'),(Q(1,500),'COMPATIBLE')]:
            self.assertEqual(study.screen(bracket,limit),status)


if __name__=='__main__':
    unittest.main()
