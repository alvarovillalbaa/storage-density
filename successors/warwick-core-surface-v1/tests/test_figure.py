from fractions import Fraction as Q
import unittest

from figure import assess, bound, channel


class PlotTests(unittest.TestCase):
    def test_axis_crosscheck(self):
        self.assertEqual(bound([100],[0,0],[150,150],0),(Q(30),Q(30)))
        self.assertEqual(bound([100],[0,0],[150,150],2),(Q("29.8"),Q("30.2")))

    def test_witness_renders_only_joint_contiguous_regions(self):
        columns = {1:{"core":(Q(32),Q(33)),"surface":(Q(28),Q(29))},
                   2:{"core":(Q(32),Q(33)),"surface":(Q(28),Q(29))},
                   4:{"core":(Q(31),Q(32)),"surface":(Q(28),Q(29))}}
        x=assess(columns,1,5,Q(30),Q("0.25"),Q(200))
        self.assertEqual(x["witness_columns"],3)
        self.assertEqual([r["lower_display_span_s"] for r in x["intervals"]],[Q(200),Q(0)])
        self.assertEqual(assess(columns,1,5,Q(30),Q(1),Q(200))["witness_columns"],0)

    def test_neutral_plot_guides_are_not_channels(self):
        rules={"core":{"min_R_minus_G":25,"min_R_minus_B":35},
               "surface":{"min_B_minus_R":27,"min_G_minus_R":14,"min_B_minus_G":8}}
        self.assertIsNone(channel((180,180,180),rules))
        self.assertEqual(channel((50,140,220),rules),"surface")
        self.assertEqual(channel((190,110,75),rules),"core")


if __name__=="__main__":
    unittest.main()
