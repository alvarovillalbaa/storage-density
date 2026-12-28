from fractions import Fraction as Q
import unittest

from discharge import Endpoint, endpoints, error_range, forecast, interval


class DischargeTests(unittest.TestCase):
    def test_integrates_product_on_partial_interval(self):
        a,b=(Q(0),Q(4),Q(2)),(Q(3600),Q(2),Q(4))
        self.assertEqual(interval(a,b,Q(1,2)),(Q(5,4),Q(13,3)))
        self.assertEqual(endpoints([a,b],[Q(3)])[Q(3)],Endpoint("crossed",Q(5,4),Q(13,3)))

    def test_first_crossing_stops_before_rebound(self):
        t=[(Q(i*3600),Q(v),Q(1)) for i,v in enumerate((4,3,4,2))]
        got=endpoints(t,[Q(5),Q(3),Q(1)])
        self.assertEqual(got[Q(5)].state,"initial_at_or_below")
        self.assertEqual(got[Q(3)].charge,1)
        self.assertEqual(got[Q(1)].state,"right_censored")

    def test_transfer_and_allocation(self):
        corners=[Endpoint("crossed",Q(q),Q(q*v)) for q,v in ((4,4),(3,4),(4,4),(2,5))]
        result=forecast(corners)
        self.assertEqual(result["reach_Wh"],Q(9,2))
        self.assertEqual(result["voltage_Wh"],Q(-5,2))
        self.assertEqual(result["error_Wh"],Q(2))
        self.assertTrue(result["reach_dominates"])

    def test_zero_reference_and_uncertain_interaction(self):
        self.assertIsNone(error_range([(Q(0),Q(2))]*4))
        self.assertEqual(error_range([(Q(1),Q(2))]*4),(Q(-3,2),Q(3)))


if __name__ == "__main__":
    unittest.main()
