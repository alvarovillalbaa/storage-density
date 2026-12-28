from unittest import TestCase

from thermal_anchor import NANO, exclusion, propagate


class ThermalAnchorTests(TestCase):
    def test_no_exchange_reaches_linear_or_clipped_projection(self):
        self.assertEqual(propagate(0, NANO, 0, 60, 240, None), 4 * NANO)
        self.assertEqual(propagate(0, -NANO, 0, 60, 240, None), -NANO)

    def test_equilibrium_and_offset_invariance(self):
        self.assertEqual(propagate(3 * NANO, 3 * NANO, 0, 60, 240, 300), 3 * NANO)
        self.assertEqual(propagate(4 * NANO, 4 * NANO, NANO, 60, 240, 300), 4 * NANO)
        with self.assertRaises(ValueError):
            propagate(0, 0, 0, 60, 60, 300)

    def test_exclusion_uses_worst_reading_corner(self):
        self.assertEqual(exclusion(0, NANO, 7 * NANO, 4, NANO // 4), ("above", NANO))
        self.assertEqual(exclusion(0, -NANO, -7 * NANO, 4, NANO // 4), ("below", NANO))
        self.assertEqual(exclusion(0, NANO, 6 * NANO, 4, NANO // 4), ("inside_or_indeterminate", 0))
        self.assertEqual(exclusion(0, NANO, 2 * NANO, 4, 0), ("inside_or_indeterminate", 0))
