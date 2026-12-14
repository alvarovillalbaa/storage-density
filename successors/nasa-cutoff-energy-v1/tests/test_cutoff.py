from decimal import Decimal as D
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cutoff_audit import cumulative,event
from metrics import crossing,locate,prefix,separate


class CutoffTests(unittest.TestCase):
    def test_partial_product_energy_at_interior_crossing(self):
        t,v,i = [0,3600],[4,2],[1,3]
        reading = locate(t,v,i,prefix(t,v,i),3)
        self.assertEqual(reading['elapsed_s'],1800)
        self.assertAlmostEqual(reading['energy_Wh'],31/12)
        a,b,c = [list(map(D,x)) for x in (t,v,i)]
        reference = event(a,b,c,cumulative(a,b,c),D(3))
        self.assertAlmostEqual(float(reference['energy_Wh']),reading['energy_Wh'])

    def test_cutoff_uses_earliest_crossing_instead_of_final_dip(self):
        self.assertEqual(crossing([4,3,4,2],3),{'status':'crossed','left_index':0,'fraction':1.0})
        self.assertEqual(crossing([3,4,2],3),{'status':'at_or_below_initial'})
        self.assertEqual(crossing([4,4,4],3),{'status':'right_censored'})

    def test_signed_decomposition_and_unpaired_observation(self):
        measured = {'status':'crossed','energy_Wh':2,'elapsed_s':2}
        predicted = {'status':'crossed','energy_Wh':4,'elapsed_s':3}
        roles = separate(measured,predicted,0.5)
        self.assertEqual(roles['own_stop_error_Wh'],2)
        self.assertEqual(roles['moved_stop_effect_Wh'],1.5)
        self.assertEqual(separate(measured,{'status':'right_censored'},0.5),
                         {'status':'observed_only','same_stop_error_Wh':0.5})
