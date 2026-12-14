"""T2 pseudo observations;registered source means are not evaluated here."""
import unittest
from fractions import Fraction as F
from decimal import Decimal as D
import oxygen as o
import reference as r


class OxygenTests(unittest.TestCase):
    def source(self,row):return dict(source_kind='published_experimental_means',solute='O2_g',solvent='demineralized_water',columns=['P_total_MPa','T_reported_C','k_reported_MPa'],water_mean_rows=[row])
    def test_exact_units(self):
        row=o.admission(self.source(['7.2','245.2','2800']))[0]
        self.assertEqual(F(row['nominal_T_K_exact']),F('518.35'));self.assertEqual(F(row['total_P_Pa_exact']),7200000);self.assertEqual(F(row['reported_k_Pa_exact']),2800000000)
    def test_independent_units(self):
        row=['7.2','245.2','2800'];a=o.admission(self.source(row))[0];b=r.converted(row);self.assertEqual(F(a['reported_k_Pa_exact']),F(b['k']))
    def test_domain_exclusion_retained(self):self.assertEqual(o.admission(self.source(['2.4','36.2','5000']))[0]['calculation_status'],'OUTSIDE_EXISTING_KERNEL_DOMAIN')
    def test_no_validation_promotion(self):self.assertFalse(o.admission(self.source(['7.2','245.2','2800']))[0]['validation_admitted'])
    def test_no_independent_holdout(self):self.assertFalse(o.admission(self.source(['7.2','245.2','2800']))[0]['independent_reference_holdout'])
    def test_wrong_units_denied(self):
        source=self.source(['7.2','245.2','2800']);source['columns'][0]='P_bar'
        with self.assertRaises(ValueError):o.admission(source)
    def test_invalid_row_denied(self):
        with self.assertRaises(ValueError):o.admission(self.source(['-1','245.2','2800']))
    def test_relative_difference(self):self.assertEqual(o.compare('200','400','.2')['nominal_model_minus_reported_relative'],D('-.5'))
    def test_ratio_route(self):self.assertAlmostEqual(o.compare('211','403','.2')['nominal_model_minus_reported_relative'],r.relative('211','403'),places=70)
    def test_outside_screen_not_physical_error(self):
        row=o.compare('200','400','.2');self.assertEqual(row['descriptive_screen'],'OUTSIDE_AUTHORED_SCREEN');self.assertFalse(row['physical_model_error_established'])


if __name__=='__main__':unittest.main()
