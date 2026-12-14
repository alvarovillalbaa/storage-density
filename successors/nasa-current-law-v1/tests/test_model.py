from collections import namedtuple
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import moment
from model import calibrate, design, statistics


Record = namedtuple('Record', 'time current temperature ambient')


class CurrentLawTests(unittest.TestCase):
    def test_response_uses_only_origin_current_and_initial_temperature(self):
        record = Record([0, 2, 4], [-4, 0, 99], [24, 98, 97], 20)
        rows = list(design(record, 2, 2))
        self.assertEqual(rows, [(22, 2, 4), (21, 1, 2)])
        self.assertEqual(rows, list(design(record._replace(temperature=[24, -98, -97]), 2, 2)))
        self.assertEqual(statistics(rows, record.temperature),
                         tuple(moment(record, Decimal(2), Decimal(2))))

    def test_fit_recovers_feasible_interior(self):
        moments = statistics([(0, 1, 1), (0, 2, 4)], [0, 7, 22])
        separation, arms = calibrate([moments], 1e-12)
        self.assertGreater(separation, 0)
        mixed = arms['nonnegative_mix']
        self.assertEqual(mixed['location'], 'interior')
        self.assertAlmostEqual(mixed['magnitude_K_per_s'], 3)
        self.assertAlmostEqual(mixed['square_K_per_s'], 4)

    def test_negative_coefficient_reduces_to_one_axis(self):
        moments = statistics([(0, 1, 1), (0, 2, 4)], [0, 1, 0])
        _, arms = calibrate([moments], 1e-12)
        self.assertEqual(arms['nonnegative_mix'], arms['magnitude'])

    def test_fixed_amplitude_design_cannot_separate_terms(self):
        moments = statistics([(0, 1, 2), (0, 2, 4)], [0, 4, 8])
        separation, arms = calibrate([moments], 1e-12)
        self.assertEqual(separation, 0)
        self.assertEqual(arms['nonnegative_mix'], arms['square'])
