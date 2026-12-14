from fractions import Fraction as Q
import unittest

from audit_intermediate import work_reference
from rates import cutoff_energy, metric_prediction


class RateStudyTests(unittest.TestCase):
    def test_fractional_contact_work_agrees_with_simpson(self):
        trace = [tuple(map(Q,r)) for r in [(1,4,2,24),(4,2,3,25)]]
        work = cutoff_energy(trace,Q(3))
        self.assertEqual(work,work_reference(trace,Q(3)))
        self.assertEqual((work["elapsed_s"],work["work_Wh"]),(Q(3,2),Q(47,14400)))

    def test_right_censored_stays_in_ledger(self):
        trace = [tuple(map(Q,r)) for r in [(1,4,2,24),(4,3,2,25)]]
        work = cutoff_energy(trace,Q(2))
        self.assertEqual(work,work_reference(trace,Q(2)))
        self.assertEqual(work["status"],"right_censored")

    def test_midpoint_equality_does_not_set_contact_time(self):
        low = [(Q(4),Q(0)),(Q(200),Q(0)),(Q(1),Q(0))]
        high = [(Q(3),Q(0)),(Q(400),Q(60)),(Q(9),Q(60))]
        pred = metric_prediction(low,high,low,Q(3),300,5)
        self.assertIsNone(pred["predicted_test_pass"])
        self.assertEqual(pred["midpoint"],[Q(7,2),Q(300),Q(5)])


if __name__ == "__main__":
    unittest.main()
