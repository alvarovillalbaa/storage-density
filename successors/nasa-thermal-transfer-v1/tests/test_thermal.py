from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import coefficients,record_terms,response,scores
from run import study
from source import Record
from thermal_audit import verify_arm
sys.path.pop(0)


class ThermalTransfer(unittest.TestCase):
    def test_stable_anchored_components_and_no_current_lookahead(self):
        a = list(response([0,10,20],[2,0,999],30,20,10))
        b = list(response([0,10,20],[2,0,-999],30,20,10))
        self.assertEqual(a,[(25,20),(22.5,10)])
        self.assertEqual(a,b)

    def test_exact_heating_fit_and_direct_replay(self):
        row = Record('fixture',1,[0,10,20],[2,0,0],[30,27,23.5],20)
        terms = {'fixture':{10:[record_terms(row,10)]}}
        fitted = coefficients(terms,['fixture'],10)
        self.assertAlmostEqual(fitted['beta_K_per_A2_s'],0.1)
        result = scores([row],fitted)
        self.assertAlmostEqual(result['macro_RMSE_K'],0.0)
        def compare(a,b):
            self.assertLess(abs(Fraction(a)-Fraction(b)),Fraction(1,10**10))
        verify_arm([row],10,Decimal('0.1'),result,compare)

    def test_full_authored_comparison_omits_each_target(self):
        identities,records = {},{}
        for i in range(8):
            key = f'fixture-{i}'
            identities[key] = {'group':i//4,'records':50,'samples':150}
            records[key] = [Record(key,j,[0,10,20],[2,0,0],[30,27,23.5],20) for j in range(50)]
        result = study({'version':'authored','tau_candidates_s':[10,20]},'unit',records,identities)
        self.assertEqual(result['counts']['forecast_comparisons'],4800)
        self.assertEqual(len(result['results']),16)
        for row in result['results']:
            self.assertNotIn(row['target_cell'],row['training_cells'])
            self.assertEqual(row['selected_tau_s'],10)
