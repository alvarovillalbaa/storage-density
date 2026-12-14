from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from calibrate import calibrated,cutoff_gain,training_data,voltage_gain
from run import score_cutoff


class CalibrationTests(unittest.TestCase):
    def test_convex_fit_penalizes_crossing_of_a_censored_case(self):
        recorded = (1,2,(1,2,False))
        censored = (1,2,(1,1,True))
        self.assertEqual(cutoff_gain([recorded,censored]),1.5)
        self.assertEqual(cutoff_gain([censored]),0)
        self.assertEqual(voltage_gain([recorded,censored]),2)

    def test_earlier_dip_counts_in_running_drop_at_stop(self):
        observed = [4,3.5,3.5,2.5]
        predicted = [4,2.5,3.8,3.0]
        event = {'status':'crossed','left_index':2,'fraction':0.8}
        _,_,terms = training_data(observed,predicted,event,3)
        self.assertEqual(terms,(1.5,1,False))
        for actual,expected in zip(calibrated(predicted,2),[4,1,3.6,2],strict=True):
            self.assertAlmostEqual(actual,expected)

    def test_observed_only_and_predicted_only_are_retained(self):
        event = {'status':'crossed','elapsed_s':60,'energy_Wh':1}
        censor = {'status':'right_censored'}
        self.assertEqual(score_cutoff(event,censor,60)['status'],'observed_only')
        self.assertEqual(score_cutoff(censor,event,60)['status'],'predicted_only')
        self.assertTrue(score_cutoff(event,{**event,'elapsed_s':120},60)['timely'])
