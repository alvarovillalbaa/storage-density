from fractions import Fraction as Q
from itertools import pairwise
import unittest

from headroom import chooser, classify, hit_windows, study, voltage_model


class Curve:
    def __init__(self,*voltages):
        self.volts = tuple(map(Q,voltages))
        self.charge = tuple(map(Q,range(len(voltages))))

    def intervals(self):
        return ((a,b,x,y) for (a,b),(x,y) in zip(pairwise(self.charge),pairwise(self.volts)))

    def at(self,q):
        for a,b,x,y in self.intervals():
            if a <= q <= b:
                return x+(y-x)*(q-a)/(b-a)
        raise ValueError("unobserved charge")


def experiment(profiles,low,high,drop):
    windows = {k:hit_windows(p,low,high) for k,p in profiles.items()}
    early = {k:w[0].start for k,w in windows.items()}
    late = {k:w[-1].stop for k,w in windows.items()}
    results,_,_ = study(profiles,low,high,early,late,[drop],voltage_model(profiles))
    return results[drop]


class HeadroomTests(unittest.TestCase):
    def test_recrossing_an_old_record_has_an_open_endpoint(self):
        curve = Curve("4","3.1","3.3","3")
        allow = chooser(hit_windows(curve,Q(3),Q("3.2")))
        self.assertTrue(allow(Q(1)))
        self.assertFalse(allow(Q(8,3)))
        self.assertTrue(allow(Q(17,6)))
        self.assertTrue(allow(Q(3)))

    def test_latest_tie_forces_both_removals(self):
        curves = {1:Curve(4,3,2),2:Curve(4,3,2),3:Curve(4,"3.6",3)}
        result = experiment(curves,Q(3),Q(3),Q("0.1"))
        self.assertEqual(result["minimum_event"]["removed"],[1,2])
        self.assertEqual(result["infimum_V"],result["supremum_V"])
        self.assertEqual(result["supremum_V"],Q("3.4"))

    def test_equality_at_excluded_limit_still_allows_strict_gain(self):
        curves = {1:Curve(4,"3.1","3.3","3.1",3,"2.9"),
                  2:Curve(4,"3.6","3.4","3.2","3.1",3),
                  3:Curve(4,4,4,"3.5","3.7",3)}
        row = experiment(curves,Q(3),Q("3.2"),Q(0))
        self.assertEqual(row["infimum_V"],Q("3.5"))
        self.assertFalse(row["infimum_attained"])
        self.assertEqual(classify(row["infimum_V"],False,row["supremum_V"],Q("3.5")),"guaranteed_gain")
        self.assertEqual(classify(row["infimum_V"],False,row["supremum_V"],Q("3.51")),"bias_sensitive")

    def test_initial_cutoff_requires_all_mandatory_cells(self):
        curves = {1:Curve("2.9",2),2:Curve("3.1",2),3:Curve(4,3)}
        row = experiment(curves,Q(3),Q("3.2"),Q(0))
        self.assertEqual(row["infimum_V"],4)
        self.assertEqual(row["supremum_V"],Q("7.1"))
        self.assertEqual(row["minimum_event"],{"first_charge_Ah":0,"removed":[1,2]})


if __name__ == "__main__":
    unittest.main()
